#![windows_subsystem = "windows"]
mod fade;
mod feedback;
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
    System::{LibraryLoader::GetModuleHandleW, Threading::CreateMutexW},
    UI::{HiDpi::*, Shell::*, WindowsAndMessaging::*},
};

const TITLE: &str = concat!("BirdyGo Atlas v", env!("CARGO_PKG_VERSION"));
const PERIODS: [u32; 5] = [1, 5, 15, 30, 60];
const TRAY: u32 = WM_APP + 1;
const DONE: u32 = WM_APP + 2;
static PERIOD: AtomicU32 = AtomicU32::new(15);
const STAGE: u32 = WM_APP + 3;
static RESTART: AtomicU32 = AtomicU32::new(0);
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
    if host.starts_with('/')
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
fn download(url: &str) -> Result<Vec<u8>> {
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
        let mut bytes = Vec::new();
        let mut buf = [0u8; 32768];
        loop {
            let mut n = 0;
            if InternetReadFile(req.0, buf.as_mut_ptr() as _, buf.len() as _, &mut n) == 0 {
                return Err(io::Error::last_os_error().into());
            }
            if n == 0 {
                return Ok(bytes);
            }
            if bytes.len() + n as usize > 32 * 1024 * 1024 {
                return Err("PNG too large".into());
            }
            bytes.extend_from_slice(&buf[..n as usize]);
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

fn update(hwnd: HWND, manual: bool) -> Result<State> {
    let url = endpoint(&fs::read_to_string("atlas.txt")?)?;
    let started = std::time::Instant::now();
    let raw = download(&url)?;
    // Let a fast LAN response leave the download message legible.
    if manual {
        thread::sleep(std::time::Duration::from_millis(650).saturating_sub(started.elapsed()));
    }
    if !hwnd.is_null() {
        unsafe {
            PostMessageW(hwnd, STAGE, 0, 0);
        }
    }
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
    let png = render(&raw, w, h, area)?;
    if hwnd.is_null() {
        fs::write("preview.png", png)?;
        return Ok(State::Applied);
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
        // Crossfading identical pixels is invisible. Reveal the same collage through paper.
        if manual {
            fade::demo();
        }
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
    if unsafe {
        SystemParametersInfoW(
            SPI_SETDESKWALLPAPER,
            0,
            name.as_ptr() as _,
            SPIF_UPDATEINIFILE | SPIF_SENDCHANGE,
        )
    } == 0
    {
        return Err(io::Error::last_os_error().into());
    }
    if let Some(f) = transition {
        f.finish()
    }
    Ok(State::Applied)
}

unsafe fn begin(hwnd: HWND, manual: bool, demo: bool) {
    if STATUS.get().busy() {
        if manual {
            feedback::show(hwnd);
        }
        return;
    }
    if !manual {
        ShowWindow(hwnd, SW_HIDE);
        KillTimer(hwnd, feedback::HIDE);
    }
    STATUS.set(if demo { State::Demo } else { State::Download });
    if manual {
        feedback::show(hwnd);
    }
    let id = hwnd as usize;
    thread::spawn(move || {
        let state = if demo {
            if fade::demo() {
                State::Finished
            } else {
                State::Unavailable
            }
        } else {
            update(id as HWND, manual).unwrap_or(State::Failed)
        };
        PostMessageW(id as HWND, DONE, state as usize, 0);
    });
}

unsafe fn notify(hwnd: HWND, action: u32) -> bool {
    let mut data: NOTIFYICONDATAW = std::mem::zeroed();
    data.cbSize = std::mem::size_of_val(&data) as u32;
    data.hWnd = hwnd;
    data.uID = 1;
    data.uFlags = NIF_MESSAGE | NIF_TIP | NIF_ICON;
    data.uCallbackMessage = TRAY;
    let tip = wide(TITLE);
    data.szTip[..tip.len()].copy_from_slice(&tip);
    // Resource 1 is the multi-size logo embedded by build.rs.
    data.hIcon = LoadImageW(
        GetModuleHandleW(null()),
        1usize as _,
        IMAGE_ICON,
        GetSystemMetrics(SM_CXSMICON),
        GetSystemMetrics(SM_CYSMICON),
        LR_SHARED,
    );
    Shell_NotifyIconW(action, &data) != 0
}

unsafe fn menu(hwnd: HWND) {
    let m = CreatePopupMenu();
    let status = STATUS.get().text();
    AppendMenuW(m, MF_GRAYED, 0, wide(TITLE).as_ptr());
    AppendMenuW(m, MF_GRAYED, 0, wide(status).as_ptr());
    AppendMenuW(m, MF_SEPARATOR, 0, null());
    AppendMenuW(
        m,
        MF_STRING,
        100,
        wide(label("Refresh now", "Actualiser maintenant")).as_ptr(),
    );
    AppendMenuW(
        m,
        MF_STRING,
        102,
        wide(label("Preview fade", "Simuler le fondu")).as_ptr(),
    );
    AppendMenuW(m, MF_SEPARATOR, 0, null());
    AppendMenuW(
        m,
        MF_GRAYED,
        0,
        wide(label("Refresh every", "Actualiser toutes les")).as_ptr(),
    );
    for n in PERIODS {
        let flags = if PERIOD.load(Ordering::Relaxed) == n {
            MF_CHECKED
        } else {
            MF_STRING
        };
        AppendMenuW(m, flags, n as _, wide(&format!("{n} min")).as_ptr());
    }
    AppendMenuW(m, MF_SEPARATOR, 0, null());
    AppendMenuW(m, MF_STRING, 101, wide(label("Quit", "Quitter")).as_ptr());
    let mut pt = POINT { x: 0, y: 0 };
    GetCursorPos(&mut pt);
    SetForegroundWindow(hwnd);
    let cmd = TrackPopupMenu(
        m,
        TPM_RETURNCMD | TPM_RIGHTBUTTON,
        pt.x,
        pt.y,
        0,
        hwnd,
        null(),
    ) as u32;
    DestroyMenu(m);
    PostMessageW(hwnd, WM_NULL, 0, 0);
    match cmd {
        100 => begin(hwnd, true, false),
        102 => begin(hwnd, true, true),
        101 => {
            DestroyWindow(hwnd);
        }
        n if PERIODS.contains(&n) => {
            if fs::write("minutes.txt", n.to_string()).is_ok() {
                PERIOD.store(n, Ordering::Relaxed);
                SetTimer(hwnd, 1, n * 60000, None);
            } else {
                MessageBoxW(
                    hwnd,
                    wide(label(
                        "Cannot save minutes.txt",
                        "Écriture de minutes.txt impossible",
                    ))
                    .as_ptr(),
                    wide("BirdyGo Atlas").as_ptr(),
                    MB_ICONERROR,
                );
            }
        }
        _ => (),
    }
}
unsafe extern "system" fn window(hwnd: HWND, msg: u32, w: WPARAM, l: LPARAM) -> LRESULT {
    match msg {
        TRAY if matches!(l as u32, WM_RBUTTONUP | WM_LBUTTONUP) => menu(hwnd),
        WM_PAINT => feedback::paint(hwnd),
        WM_TIMER if w == feedback::HIDE => {
            KillTimer(hwnd, w);
            ShowWindow(hwnd, SW_HIDE);
        }
        WM_LBUTTONUP => {
            KillTimer(hwnd, feedback::HIDE);
            ShowWindow(hwnd, SW_HIDE);
        }
        WM_TIMER | WM_DISPLAYCHANGE => begin(hwnd, false, false),
        WM_SETTINGCHANGE if w == SPI_SETWORKAREA as usize => begin(hwnd, false, false),
        STAGE | DONE => {
            let state = if msg == STAGE {
                State::Preparing
            } else {
                [
                    State::Applied,
                    State::Same,
                    State::Finished,
                    State::Unavailable,
                ]
                .into_iter()
                .find(|s| *s as usize == w)
                .unwrap_or(State::Failed)
            };
            STATUS.set(state);
            if IsWindowVisible(hwnd) != 0 {
                feedback::show(hwnd);
            }
        }
        WM_DESTROY => {
            notify(hwnd, NIM_DELETE);
            PostQuitMessage(0);
        }
        n if n == RESTART.load(Ordering::Relaxed) => {
            notify(hwnd, NIM_ADD);
        }
        _ => return DefWindowProcW(hwnd, msg, w, l),
    }
    0
}

unsafe fn run() -> Result<()> {
    SetProcessDpiAwarenessContext(DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2);
    std::env::set_current_dir(std::env::current_exe()?.parent().unwrap())?;
    if std::env::args().nth(1).as_deref() == Some("--preview") {
        return update(null_mut(), false).map(|_| ());
    }
    let mutex = CreateMutexW(null(), 0, wide("Local\\BirdyGoAtlasWallpaper").as_ptr());
    if mutex.is_null() || GetLastError() == ERROR_ALREADY_EXISTS {
        return Ok(());
    }
    if fs::read_to_string("atlas.txt")
        .ok()
        .and_then(|v| endpoint(&v).ok())
        .is_none()
    {
        return Err(label(
            "Set the Atlas URL in atlas.txt next to the executable.",
            "Indiquez l’adresse d’Atlas dans atlas.txt à côté du programme.",
        )
        .into());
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
        WS_EX_NOACTIVATE | WS_EX_TOOLWINDOW,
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
    if hwnd.is_null() || !notify(hwnd, NIM_ADD) || SetTimer(hwnd, 1, n * 60000, None) == 0 {
        return Err(io::Error::last_os_error().into());
    }
    STATUS.set(State::Same);
    begin(
        hwnd,
        std::env::args().nth(1).as_deref() == Some("--refresh"),
        false,
    );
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
}
