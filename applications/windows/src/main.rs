#![windows_subsystem = "windows"]
mod canvas;
mod fade;
mod feedback;
mod menu;
mod prefs;
mod source;
mod tray;
use feedback::{State, STATUS};
use image::{ImageFormat, RgbImage};
use std::{
    fs, io,
    ptr::{null, null_mut},
    sync::atomic::{AtomicU32, Ordering},
    thread,
};
use windows_sys::Win32::{
    Foundation::*,
    Globalization::GetUserDefaultUILanguage,
    Networking::WinInet::*,
    Storage::Packaging::Appx::GetCurrentPackageFamilyName,
    System::{
        LibraryLoader::GetModuleHandleW,
        Threading::{
            CreateMutexW, OpenProcess, QueryFullProcessImageNameW, WaitForSingleObject,
            PROCESS_NAME_WIN32, PROCESS_QUERY_LIMITED_INFORMATION, PROCESS_SYNCHRONIZE,
        },
    },
    UI::{HiDpi::*, Shell::*, WindowsAndMessaging::*},
};

const TITLE: &str = concat!("BirdyGo Atlas v", env!("CARGO_PKG_VERSION"));
const PERIODS: [u32; 5] = [1, 5, 15, 30, 60];
const TRAY: u32 = WM_APP + 1;
const DONE: u32 = WM_APP + 2;
static PERIOD: AtomicU32 = AtomicU32::new(15);
const PROGRESS: u32 = WM_APP + 4;
const STAGE: u32 = WM_APP + 3;
static RESTART: AtomicU32 = AtomicU32::new(0);
static SHOW: AtomicU32 = AtomicU32::new(0);
type Result<T> = std::result::Result<T, Box<dyn std::error::Error>>;

fn wide(s: &str) -> Vec<u16> {
    s.encode_utf16().chain([0]).collect()
}
fn label(en: &'static str, fr: &'static str) -> &'static str {
    if unsafe { GetUserDefaultUILanguage() } & 1023 == 12 {
        fr
    } else {
        en
    }
}
fn version() -> u32 {
    [
        env!("CARGO_PKG_VERSION_MAJOR"),
        env!("CARGO_PKG_VERSION_MINOR"),
        env!("CARGO_PKG_VERSION_PATCH"),
    ]
    .iter()
    .fold(0, |v, part| v << 8 | part.parse::<u32>().unwrap_or(0))
}
fn period(value: &str) -> u32 {
    value
        .trim()
        .parse()
        .ok()
        .filter(|n| PERIODS.contains(n))
        .unwrap_or(15)
}
fn endpoint(value: &str) -> Result<String> {
    let base = value.trim().trim_end_matches('/');
    let host = base
        .strip_prefix("https://")
        .or_else(|| base.strip_prefix("http://"))
        .ok_or("HTTP(S)")?;
    if host
        .chars()
        .any(|c| c.is_whitespace() || c.is_control() || c == '\\')
        || host.starts_with(['/', ':'])
        || host.is_empty()
        || host.contains(['@', '?', '#', '\\', '\0'])
        || host.chars().any(char::is_whitespace)
    {
        return Err("Invalid Atlas URL".into());
    }
    Ok(format!(
        "{}/collage.png",
        base.trim_end_matches("/collage.png")
    ))
}

struct Internet(*const core::ffi::c_void);
impl Drop for Internet {
    fn drop(&mut self) {
        unsafe {
            InternetCloseHandle(self.0);
        }
    }
}
impl Internet {
    fn check(p: *const core::ffi::c_void) -> Result<Self> {
        if p.is_null() {
            Err(io::Error::last_os_error().into())
        } else {
            Ok(Self(p))
        }
    }
}
fn percent(received: usize, total: u32) -> Option<u32> {
    if total == 0 || received > total as usize {
        return None;
    }
    Some((received as u64 * 100 / total as u64) as u32)
}
fn download(url: &str, mut progress: impl FnMut(usize, u32)) -> Result<Vec<u8>> {
    unsafe {
        let session = Internet::check(InternetOpenW(
            wide("BirdyGo Atlas").as_ptr(),
            INTERNET_OPEN_TYPE_PRECONFIG,
            null(),
            null(),
            0,
        ))?;
        let timeout = 30000u32;
        for option in [
            INTERNET_OPTION_CONNECT_TIMEOUT,
            INTERNET_OPTION_RECEIVE_TIMEOUT,
        ] {
            InternetSetOptionW(session.0, option, &timeout as *const _ as _, 4);
        }
        let flags = INTERNET_FLAG_RELOAD
            | INTERNET_FLAG_NO_CACHE_WRITE
            | INTERNET_FLAG_NO_COOKIES
            | INTERNET_FLAG_NO_AUTH
            | INTERNET_FLAG_NO_UI;
        let req = Internet::check(InternetOpenUrlW(
            session.0,
            wide(url).as_ptr(),
            null(),
            0,
            flags,
            0,
        ))?;
        let mut status = 0u32;
        let mut size = 4;
        if HttpQueryInfoW(
            req.0,
            HTTP_QUERY_STATUS_CODE | HTTP_QUERY_FLAG_NUMBER,
            &mut status as *mut _ as _,
            &mut size,
            null_mut(),
        ) == 0
            || status != 200
        {
            return Err("HTTP error".into());
        }
        // Older servers ignore unknown parameters. Never pass their default
        // image off as the selected preview.
        if let Some((_, expected)) = url.split_once("&wallpaper=") {
            let mut field = [0u16; 64];
            let key = wide("X-Atlas-Wallpaper");
            field[..key.len()].copy_from_slice(&key);
            let mut bytes = std::mem::size_of_val(&field) as u32;
            if HttpQueryInfoW(
                req.0,
                HTTP_QUERY_CUSTOM,
                field.as_mut_ptr() as _,
                &mut bytes,
                null_mut(),
            ) == 0
                || String::from_utf16_lossy(&field[..bytes as usize / 2]).trim_end_matches('\0')
                    != expected
            {
                return Err("Update Atlas server".into());
            }
        }
        let mut total = 0u32;
        size = 4;
        if HttpQueryInfoW(
            req.0,
            HTTP_QUERY_CONTENT_LENGTH | HTTP_QUERY_FLAG_NUMBER,
            &mut total as *mut _ as _,
            &mut size,
            null_mut(),
        ) == 0
        {
            total = 0
        }
        if total > 32 * 1024 * 1024 {
            return Err("PNG too large".into());
        }
        progress(0, total);
        let mut bytes = Vec::new();
        let mut buf = [0u8; 32768];
        loop {
            let mut n = 0;
            if InternetReadFile(req.0, buf.as_mut_ptr() as _, buf.len() as _, &mut n) == 0 {
                return Err(io::Error::last_os_error().into());
            }
            if n == 0 {
                if total != 0 && bytes.len() != total as usize {
                    return Err("Incomplete transfer".into());
                }
                return Ok(bytes);
            }
            if bytes.len() + n as usize > 32 * 1024 * 1024 {
                return Err("PNG too large".into());
            }
            bytes.extend_from_slice(&buf[..n as usize]);
            progress(bytes.len(), total);
        }
    }
}

// Pad at the original resolution. Windows performs the only resize.
fn render(bytes: &[u8], w: u32, h: u32, area: RECT) -> Result<Vec<u8>> {
    let reader = image::io::Reader::with_format(io::Cursor::new(bytes), ImageFormat::Png);
    let (x, y) = reader.into_dimensions()?;
    if area.left < 0
        || area.top < 0
        || area.right <= area.left
        || area.bottom <= area.top
        || area.right as u32 > w
        || area.bottom as u32 > h
    {
        return Err("Invalid Windows work area".into());
    }
    // Keep the entire monitor as the canvas, but fit the birds inside the usable rectangle.
    let aw = area.right - area.left;
    let ah = area.bottom - area.top;
    let scale = (x as f64 / aw as f64).max(y as f64 / ah as f64);
    let width = (w as f64 * scale).round() as u32;
    let height = (h as f64 * scale).round() as u32;
    let left = ((area.left as f64 + aw as f64 / 2.) * scale - x as f64 / 2.).round() as i64;
    let top = ((area.top as f64 + ah as f64 / 2.) * scale - y as f64 / 2.).round() as i64;
    if width > 16384 || height > 16384 || width as u64 * height as u64 > 24000000 {
        return Err("Invalid dimensions".into());
    }
    let img = image::load_from_memory_with_format(bytes, ImageFormat::Png)?;
    if (x, y) == (width, height) {
        return Ok(bytes.to_vec());
    }
    let src = img.into_rgb8();
    let mut dst = RgbImage::from_pixel(width, height, *src.get_pixel(0, 0));
    image::imageops::replace(&mut dst, &src, left, top);
    let mut out = io::Cursor::new(Vec::new());
    dst.write_to(&mut out, ImageFormat::Png)?;
    Ok(out.into_inner())
}

// The primary monitor in physical pixels, and the part of it the taskbar leaves free.
fn screen() -> Result<(u32, u32, RECT)> {
    let (w, h) = unsafe {
        (
            GetSystemMetrics(SM_CXSCREEN) as u32,
            GetSystemMetrics(SM_CYSCREEN) as u32,
        )
    };
    if w == 0 || h == 0 {
        return Err("No screen".into());
    }
    let mut area = RECT {
        left: 0,
        top: 0,
        right: w as i32,
        bottom: h as i32,
    };
    unsafe {
        SystemParametersInfoW(SPI_GETWORKAREA, 0, &mut area as *mut _ as _, 0);
    }
    Ok((w, h, area))
}

// Ask the server for the birds at the free area's size and orientation. A server
// that ignores the query sends its own page, which `render` pads as before.
fn sized(url: &str, area: RECT) -> String {
    format!(
        "{url}?w={}&h={}",
        area.right - area.left,
        area.bottom - area.top
    )
}

fn wallpaper_url(url: &str, area: RECT, layout: usize) -> String {
    let mut url = sized(url, area);
    if layout != 0 {
        url.push_str("&wallpaper=");
        url.push_str(prefs::LAYOUTS[layout]);
    }
    url
}

#[test]
fn layout_request_keeps_legacy_url_by_default() {
    let r = RECT {
        left: 0,
        top: 0,
        right: 1920,
        bottom: 1040,
    };
    assert_eq!(wallpaper_url("x", r, 0), "x?w=1920&h=1040");
    assert_eq!(wallpaper_url("x", r, 3), "x?w=1920&h=1040&wallpaper=plate");
}

fn apply(path: &[u16]) -> Result<()> {
    if store_folder().is_some() {
        return apply_from_store(path);
    }
    if unsafe {
        SystemParametersInfoW(
            SPI_SETDESKWALLPAPER,
            0,
            path.as_ptr() as _,
            SPIF_UPDATEINIFILE | SPIF_SENDCHANGE,
        )
    } == 0
    {
        return Err(io::Error::last_os_error().into());
    }
    Ok(())
}

// SystemParametersInfoW saves the wallpaper in HKCU from this process, and Windows redirects a
// Store copy's HKCU writes to a private hive, so the choice would not outlive the session.
// Explorer carries out this call and saves it for real.
fn apply_from_store(path: &[u16]) -> Result<()> {
    use windows::{
        core::PCWSTR,
        Win32::{
            System::Com::{
                CoCreateInstance, CoInitializeEx, CoUninitialize, CLSCTX_ALL,
                COINIT_APARTMENTTHREADED,
            },
            UI::Shell::{DesktopWallpaper, IDesktopWallpaper},
        },
    };
    unsafe {
        CoInitializeEx(None, COINIT_APARTMENTTHREADED).ok()?;
        let result = CoCreateInstance(&DesktopWallpaper, None, CLSCTX_ALL)
            .and_then(|w: IDesktopWallpaper| w.SetWallpaper(PCWSTR::null(), PCWSTR(path.as_ptr())));
        CoUninitialize();
        Ok(result?)
    }
}

fn update(hwnd: HWND, manual: bool) -> Result<State> {
    let src = if hwnd.is_null() && !std::path::Path::new("atlas.txt").exists() {
        None
    } else {
        source::configured()?
    };
    source::OFFLINE.store(src.is_none(), Ordering::Relaxed);
    let (w, h, area) = screen()?;
    let started = std::time::Instant::now();
    let raw = if let Some(url) = src {
        match download(
            &wallpaper_url(&url, area, prefs::LAYOUT.load(Ordering::Relaxed) as usize),
            |received, total| {
                if !hwnd.is_null() {
                    unsafe {
                        PostMessageW(hwnd, PROGRESS, received, total as isize);
                    }
                }
            },
        ) {
            Ok(bytes) => bytes,
            Err(_) if !hwnd.is_null() => return Ok(State::Offline),
            Err(e) => return Err(e),
        }
    } else {
        source::next_plate()
    };
    // Only hold presentation. Network reads are never throttled.
    let visible = manual || !prefs::QUIET.load(Ordering::Relaxed);
    if !hwnd.is_null() {
        if visible {
            use std::time::Duration;
            thread::sleep(
                Duration::from_millis(1450)
                    .saturating_sub(started.elapsed())
                    .max(Duration::from_millis(420)),
            );
        }
        unsafe {
            PostMessageW(hwnd, STAGE, 0, 0);
        }
    }
    let prepare_start = std::time::Instant::now();
    let png = render(&raw, w, h, area)?;
    if hwnd.is_null() {
        fs::write("preview.png", png)?;
        return Ok(State::Applied);
    }
    if visible && prefs::animated() {
        thread::sleep(
            std::time::Duration::from_millis(1000).saturating_sub(prepare_start.elapsed()),
        );
    }
    let path = std::env::current_dir()?.join("BirdyGo.png");
    let name = wide(path.to_str().ok_or("Path")?);
    let mut current = [0u16; 1024];
    unsafe {
        SystemParametersInfoW(
            SPI_GETDESKWALLPAPER,
            current.len() as _,
            current.as_mut_ptr() as _,
            0,
        );
    }
    let old = fs::read(&path).ok();
    let same = old.as_ref() == Some(&png);
    if same && current.starts_with(&name) {
        return Ok(State::Same);
    }
    let transition = if current.starts_with(&name) {
        old.as_deref().and_then(|b| fade::Fade::start(b, w, h))
    } else {
        None
    };
    if !same {
        fs::write("BirdyGo.tmp", png)?;
        fs::rename("BirdyGo.tmp", &path)?;
    }
    apply(&name)?;
    if let Some(f) = transition {
        f.finish()
    }
    Ok(State::Applied)
}

thread_local! {
    static PREVIEW_PENDING:std::cell::Cell<bool>=const{std::cell::Cell::new(false)};
}
unsafe fn begin(hwnd: HWND, manual: bool, demo: bool) {
    if source::choosing() {
        return;
    }
    if STATUS.get().busy() {
        if demo && STATUS.get() != State::Demo {
            PREVIEW_PENDING.set(true);
        }
        if manual {
            feedback::open(hwnd);
        }
        return;
    }
    let visible = manual || !prefs::QUIET.load(Ordering::Relaxed);
    let initial = if demo { State::Demo } else { State::Download };
    STATUS.set(initial);
    feedback::reset(hwnd, initial);
    if visible {
        feedback::open(hwnd);
        tray::play(hwnd, tray::Motion::Loading);
    }
    let id = hwnd as usize;
    thread::spawn(move || {
        let state = if demo {
            // Wait for the popup to disappear before starting the preview.
            thread::sleep(std::time::Duration::from_millis(550));
            let png = fs::read("BirdyGo.png").ok();
            if fade::demo(id as HWND, png.as_deref()) {
                State::Finished
            } else {
                State::Unavailable
            }
        } else {
            update(id as HWND, manual).unwrap_or(State::Failed)
        };
        PostMessageW(id as HWND, DONE, state as usize, visible as isize);
    });
}

unsafe fn notify(hwnd: HWND, action: u32, icon: HICON) -> bool {
    let mut data: NOTIFYICONDATAW = std::mem::zeroed();
    data.cbSize = std::mem::size_of_val(&data) as u32;
    data.hWnd = hwnd;
    data.uID = 1;
    data.uFlags = NIF_MESSAGE | NIF_TIP | NIF_ICON;
    data.uCallbackMessage = TRAY;
    let tip = wide(TITLE);
    data.szTip[..tip.len()].copy_from_slice(&tip);
    // Resource 1 is the multi-size logo embedded by build.rs.
    data.hIcon = if !icon.is_null() {
        icon
    } else {
        LoadImageW(
            GetModuleHandleW(null()),
            1usize as _,
            IMAGE_ICON,
            GetSystemMetrics(SM_CXSMICON),
            GetSystemMetrics(SM_CYSMICON),
            LR_SHARED,
        )
    };
    Shell_NotifyIconW(action, &data) != 0
}

unsafe extern "system" fn window(hwnd: HWND, msg: u32, w: WPARAM, l: LPARAM) -> LRESULT {
    match msg {
        TRAY if matches!(l as u32, WM_LBUTTONUP | WM_RBUTTONUP | WM_CONTEXTMENU) => {
            feedback::dismiss(hwnd, true);
            if !STATUS.get().busy() {
                tray::play(hwnd, tray::Motion::Click);
            }
            menu::toggle();
        }
        WM_PAINT => feedback::paint(hwnd),
        WM_TIMER if w == canvas::TICK => feedback::tick(hwnd),
        WM_TIMER if w == tray::TIMER => tray::step(hwnd),
        WM_LBUTTONUP => feedback::dismiss(hwnd, false),
        WM_TIMER if w == 1 => begin(hwnd, false, false),
        WM_DISPLAYCHANGE => begin(hwnd, false, false),
        WM_SETTINGCHANGE if w == SPI_SETWORKAREA as usize => begin(hwnd, false, false),
        PROGRESS => feedback::progress(hwnd, w, l as u32),
        STAGE | DONE => {
            let state = if msg == STAGE {
                State::Preparing
            } else {
                [
                    State::Applied,
                    State::Same,
                    State::Offline,
                    State::Finished,
                    State::Unavailable,
                ]
                .into_iter()
                .find(|s| *s as usize == w)
                .unwrap_or(State::Failed)
            };
            feedback::change(hwnd, state);
            if msg == DONE {
                if !matches!(state, State::Finished | State::Unavailable) {
                    menu::completed();
                }
                if PREVIEW_PENDING.replace(false) {
                    begin(hwnd, true, true);
                    return 0;
                }
                if l != 0 {
                    tray::play(
                        hwnd,
                        if state.error() {
                            tray::Motion::Error
                        } else {
                            tray::Motion::Success
                        },
                    );
                }
            }
        }
        WM_DESTROY => {
            notify(hwnd, NIM_DELETE, null_mut());
            PostQuitMessage(0);
        }
        n if n == RESTART.load(Ordering::Relaxed) => {
            notify(hwnd, NIM_ADD, null_mut());
        }
        n if n == SHOW.load(Ordering::Relaxed) => {
            feedback::dismiss(hwnd, true);
            menu::open();
            return version() as LRESULT;
        }
        _ => return DefWindowProcW(hwnd, msg, w, l),
    }
    0
}

// A second launch shows the running copy's menu, or replaces the copy when it is older.
// 0.5.0 leaves SHOW unanswered, so 0 marks a copy older than every release that answers.
// A running exe cannot be overwritten, so once the old copy has quit this one copies itself
// over it and starts from there, keeping the settings that live next to it.
unsafe fn handover(mutex: HANDLE) -> bool {
    let hwnd = FindWindowW(wide("BirdyGo Atlas").as_ptr(), null());
    if hwnd.is_null() {
        return false;
    }
    let mut pid = 0;
    GetWindowThreadProcessId(hwnd, &mut pid);
    AllowSetForegroundWindow(pid);
    if SendMessageW(hwnd, SHOW.load(Ordering::Relaxed), 0, 0) as u32 >= version() {
        return false;
    }
    let ask = label(
        "An older BirdyGo Atlas is already running. Replace it with this version? Your settings are kept.",
        "Une version plus ancienne de BirdyGo Atlas est déjà ouverte. La remplacer par celle-ci ? Tes réglages sont conservés.",
    );
    if MessageBoxW(
        null_mut(),
        wide(ask).as_ptr(),
        wide(TITLE).as_ptr(),
        MB_YESNO | MB_ICONQUESTION,
    ) != IDYES
    {
        return false;
    }
    let process = OpenProcess(
        PROCESS_SYNCHRONIZE | PROCESS_QUERY_LIMITED_INFORMATION,
        0,
        pid,
    );
    if process.is_null() {
        SendMessageW(hwnd, WM_CLOSE, 0, 0);
        return true;
    }
    let mut buf = [0u16; 1024];
    let mut len = buf.len() as u32;
    let found = QueryFullProcessImageNameW(process, PROCESS_NAME_WIN32, buf.as_mut_ptr(), &mut len);
    SendMessageW(hwnd, WM_CLOSE, 0, 0);
    WaitForSingleObject(process, 5000);
    CloseHandle(process);
    let old = std::path::PathBuf::from(String::from_utf16_lossy(&buf[..len as usize]));
    let Ok(this) = std::env::current_exe() else {
        return true;
    };
    // Windows alone updates the Store copy, so it takes over without touching the other exe.
    if store_folder().is_some() || found == 0 || old == this || fs::copy(&this, &old).is_err() {
        return true;
    }
    CloseHandle(mutex);
    std::process::Command::new(&old).spawn().is_err()
}

// The Microsoft Store copy runs from a read-only folder, so its settings and wallpaper live in
// the package's LocalState. This is the folder's real path, which Explorer can read as well.
// Every other copy keeps its files next to the exe.
fn store_folder() -> Option<std::path::PathBuf> {
    let mut buf = [0u16; 256];
    let mut len = buf.len() as u32;
    if unsafe { GetCurrentPackageFamilyName(&mut len, buf.as_mut_ptr()) } != ERROR_SUCCESS {
        return None;
    }
    let family = String::from_utf16_lossy(&buf[..len as usize - 1]);
    let local = std::path::PathBuf::from(std::env::var_os("LOCALAPPDATA")?);
    Some(local.join("Packages").join(family).join("LocalState"))
}

#[test]
fn only_a_store_copy_has_a_store_folder() {
    assert_eq!(store_folder(), None);
}

unsafe fn run() -> Result<()> {
    SetProcessDpiAwarenessContext(DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2);
    if let Some(folder) = store_folder() {
        fs::create_dir_all(&folder)?;
        std::env::set_current_dir(folder)?;
    } else {
        std::env::set_current_dir(std::env::current_exe()?.parent().unwrap())?;
    }
    prefs::load();
    if std::env::args().nth(1).as_deref() == Some("--preview") {
        return update(null_mut(), false).map(|_| ());
    }
    SHOW.store(
        RegisterWindowMessageW(wide("BirdyGoAtlasShow").as_ptr()),
        Ordering::Relaxed,
    );
    let mutex = CreateMutexW(null(), 0, wide("Local\\BirdyGoAtlasWallpaper").as_ptr());
    let running = GetLastError() == ERROR_ALREADY_EXISTS;
    if mutex.is_null() || running && !handover(mutex) {
        return Ok(());
    }
    let configured = source::configured();
    match &configured {
        Ok(addr) => source::OFFLINE.store(addr.is_none(), Ordering::Relaxed),
        Err(_) => {
            if !source::choose()? {
                return Ok(());
            }
        }
    }
    let n = period(&fs::read_to_string("minutes.txt").unwrap_or_default());
    PERIOD.store(n, Ordering::Relaxed);
    RESTART.store(
        RegisterWindowMessageW(wide("TaskbarCreated").as_ptr()),
        Ordering::Relaxed,
    );
    let name = wide("BirdyGo Atlas");
    let mut class: WNDCLASSW = std::mem::zeroed();
    class.hInstance = GetModuleHandleW(null());
    class.lpszClassName = name.as_ptr();
    class.lpfnWndProc = Some(window);
    RegisterClassW(&class);
    let hwnd = CreateWindowExW(
        WS_EX_LAYERED | WS_EX_NOACTIVATE | WS_EX_TOOLWINDOW,
        name.as_ptr(),
        name.as_ptr(),
        WS_POPUP,
        0,
        0,
        0,
        0,
        null_mut(),
        null_mut(),
        class.hInstance,
        null(),
    );
    if hwnd.is_null()
        || !notify(hwnd, NIM_ADD, null_mut())
        || SetTimer(hwnd, 1, n * 60000, None) == 0
    {
        return Err(io::Error::last_os_error().into());
    }
    menu::init(hwnd)?;
    STATUS.set(State::Same);
    // A source that was just chosen shows its first wallpaper like a manual refresh: with the
    // status card by the clock, and with a visible result when the image or the server fails.
    let manual = configured.is_err() || std::env::args().nth(1).as_deref() == Some("--refresh");
    begin(hwnd, manual, false);
    let mut msg: MSG = std::mem::zeroed();
    while GetMessageW(&mut msg, null_mut(), 0, 0) > 0 {
        DispatchMessageW(&msg);
    }
    CloseHandle(mutex);
    Ok(())
}
fn main() {
    unsafe {
        if let Err(e) = run() {
            if std::env::args().nth(1).as_deref() != Some("--preview") {
                MessageBoxW(
                    null_mut(),
                    wide(&e.to_string()).as_ptr(),
                    wide("BirdyGo Atlas").as_ptr(),
                    MB_ICONERROR,
                );
            }
            std::process::exit(1)
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn measured_transfer() {
        assert_eq!(percent(0, 0), None);
        assert_eq!(percent(45, 0), None);
        assert_eq!(percent(1, 3), Some(33));
        assert_eq!(percent(1527078, 1527078), Some(100));
        assert_eq!(percent(32 * 1024 * 1024, 32 * 1024 * 1024), Some(100));
    }
    #[test]
    fn settings() {
        for n in PERIODS {
            assert_eq!(period(&format!("{n}\n")), n)
        }
        for bad in ["", "0", "999", "-1"] {
            assert_eq!(period(bad), 15)
        }
    }
    #[test]
    fn urls() {
        assert_eq!(
            endpoint(" https://example.org/a/ ").unwrap(),
            "https://example.org/a/collage.png"
        );
        assert_eq!(
            endpoint("http://localhost:8185/collage.png").unwrap(),
            "http://localhost:8185/collage.png"
        );
        for bad in ["file:///a", "http://user:pass@example.org", "http:///a"] {
            assert!(endpoint(bad).is_err())
        }
    }
    #[test]
    fn asks_for_the_free_area() {
        let area = RECT {
            bottom: 1392,
            ..full(2560, 1440)
        };
        assert_eq!(
            sized("http://atlas.local:8185/collage.png", area),
            "http://atlas.local:8185/collage.png?w=2560&h=1392"
        );
    }
    fn full(w: u32, h: u32) -> RECT {
        RECT {
            left: 0,
            top: 0,
            right: w as i32,
            bottom: h as i32,
        }
    }
    #[test]
    fn taskbar() {
        let mut img = RgbImage::new(4, 4);
        img.put_pixel(1, 1, image::Rgb([1, 2, 3]));
        let mut png = io::Cursor::new(Vec::new());
        img.write_to(&mut png, ImageFormat::Png).unwrap();
        for (area, x, y) in [
            (full(6, 4), 2, 1),
            (
                RECT {
                    top: 2,
                    ..full(6, 6)
                },
                2,
                3,
            ),
            (full(4, 6), 1, 2),
            (
                RECT {
                    left: 2,
                    ..full(6, 6)
                },
                3,
                2,
            ),
        ] {
            let bytes = render(png.get_ref(), 6, 6, area).unwrap();
            let out = image::load_from_memory(&bytes).unwrap().into_rgb8();
            assert_eq!(out.dimensions(), (6, 6));
            assert_eq!(out.get_pixel(x, y), img.get_pixel(1, 1));
        }
    }
    #[test]
    fn wallpaper() {
        assert!(render(b"<html>", 3, 2, full(3, 2)).is_err());
        let mut img = RgbImage::new(4, 4);
        img.put_pixel(3, 3, image::Rgb([7, 9, 10]));
        let mut png = io::Cursor::new(Vec::new());
        img.write_to(&mut png, ImageFormat::Png).unwrap();
        assert_eq!(
            render(png.get_ref(), 1, 1, full(1, 1)).unwrap(),
            *png.get_ref()
        );
        for (w, h, x, y) in [(3, 2, 4, 3), (2, 3, 3, 4)] {
            let out = image::load_from_memory(&render(png.get_ref(), w, h, full(w, h)).unwrap())
                .unwrap()
                .into_rgb8();
            assert_eq!(out.dimensions(), (w * 2, h * 2));
            assert_eq!(out.get_pixel(x, y), img.get_pixel(3, 3));
        }
    }

    #[test]
    fn response_lengths() {
        use std::{
            io::{Read, Write},
            net::TcpListener,
        };
        for length in [Some(100000), None, Some(200000)] {
            let server = TcpListener::bind("127.0.0.1:0").unwrap();
            let url = format!("http://{}/collage.png", server.local_addr().unwrap());
            let task = thread::spawn(move || {
                let (mut client, _) = server.accept().unwrap();
                let mut request = [0; 4096];
                client.read_exact(&mut request[..4]).unwrap();
                let _ = client.read(&mut request).unwrap();
                let header = length
                    .map(|n| format!("Content-Length: {n}\r\n"))
                    .unwrap_or_default();
                write!(
                    client,
                    "HTTP/1.1 200 OK\r\n{header}Connection: close\r\n\r\n"
                )
                .unwrap();
                client.write_all(&vec![1; 100000]).unwrap();
            });
            let mut events = vec![];
            let result = download(&url, |n, total| events.push((n, total)));
            task.join().unwrap();
            if length == Some(200000) {
                assert!(result.is_err());
                continue;
            }
            assert_eq!(result.unwrap().len(), 100000);
            assert!(events.len() > 3);
            assert_eq!(events[0], (0, length.unwrap_or_default()));
            assert!(events.windows(2).all(|p| p[0].0 < p[1].0));
            assert_eq!(events.last(), Some(&(100000, length.unwrap_or_default())));
        }
    }

    #[test]
    #[ignore = "requires ATLAS_TEST_URL pointing to an Atlas server with Content-Length"]
    fn live_progress() {
        let url = endpoint(&std::env::var("ATLAS_TEST_URL").unwrap()).unwrap();
        let mut events = Vec::new();
        let bytes = download(&url, |n, total| events.push((n, total))).unwrap();
        let (n, total) = *events.last().unwrap();
        assert_eq!(bytes.len(), n);
        assert_eq!(percent(n, total), Some(100));
        assert!(events
            .windows(2)
            .all(|e| e[1].0 > e[0].0 && e[1].1 == total));
        println!("{} reads, {n} of {total} bytes", events.len() - 1);
    }
}

#[test]
fn requires_server_confirmation_for_custom_wallpapers() {
    use std::{
        io::{Read, Write},
        net::TcpListener,
    };
    for header in [
        "",
        "X-Atlas-Wallpaper: plate\r\n",
        "X-Atlas-Wallpaper: desktop\r\n",
    ] {
        let server = TcpListener::bind("127.0.0.1:0").unwrap();
        let url = format!(
            "http://{}/collage.png?w=800&h=450&wallpaper=desktop",
            server.local_addr().unwrap()
        );
        let task = thread::spawn(move || {
            let (mut client, _) = server.accept().unwrap();
            let mut request = [0; 4096];
            client.read(&mut request).unwrap();
            write!(
                client,
                "HTTP/1.1 200 OK\r\n{header}Content-Length: 2\r\nConnection: close\r\n\r\nok"
            )
            .unwrap();
        });
        let result = download(&url, |_, _| {});
        task.join().unwrap();
        assert_eq!(result.is_ok(), header.contains("desktop"));
    }
}
