// Configuration lives next to the executable. Existing one-line server URLs still work.
use super::*;
use std::sync::atomic::AtomicBool;
#[path = "welcome.rs"]
mod welcome;
use windows_sys::Win32::{Graphics::Gdi::InvalidateRect, UI::Controls::EM_SETLIMITTEXT};

unsafe fn selected(h: HWND) -> i32 {
    GetWindowLongPtrW(h, GWLP_USERDATA) as i32
}
// The template's dialog units are not square and round differently at each DPI, so the
// window and its controls are placed in the logical pixels welcome.rs paints in.
unsafe fn select(h: HWND, id: i32) {
    SetWindowLongPtrW(h, GWLP_USERDATA, id as isize);
    let dpi = GetDpiForWindow(h);
    let px = |n: i32| (n * dpi as i32 + 48) / 96;
    let mut frame = RECT {
        left: 0,
        top: 0,
        right: px(welcome::W),
        bottom: px(welcome::H),
    };
    let style = |index| GetWindowLongW(h, index) as u32;
    AdjustWindowRectExForDpi(&mut frame, style(GWL_STYLE), 0, style(GWL_EXSTYLE), dpi);
    SetWindowPos(
        h,
        null_mut(),
        0,
        0,
        frame.right - frame.left,
        frame.bottom - frame.top,
        SWP_NOMOVE | SWP_NOZORDER,
    );
    for control in [DEMO, SERVER, IDCANCEL, IDOK, ADDRESS] {
        let [x, y, w, height] = welcome::place(control, id == SERVER);
        // The address field ends on top of the server card that grows to hold it.
        let flags = if control == ADDRESS { 0 } else { SWP_NOZORDER };
        let win = GetDlgItem(h, control);
        SetWindowPos(win, HWND_TOP, px(x), px(y), px(w), px(height), flags);
        InvalidateRect(win, null(), 0);
    }
    let show = if id == SERVER { SW_SHOW } else { SW_HIDE };
    ShowWindow(GetDlgItem(h, ADDRESS), show);
}
pub static OFFLINE: AtomicBool = AtomicBool::new(false);
static CHOOSING: AtomicBool = AtomicBool::new(false);
static VISIT: AtomicU32 = AtomicU32::new(0);
const PLATES: [&[u8]; 12] = [
    include_bytes!("../demo/1.png"),
    include_bytes!("../demo/2.png"),
    include_bytes!("../demo/3.png"),
    include_bytes!("../demo/4.png"),
    include_bytes!("../demo/5.png"),
    include_bytes!("../demo/6.png"),
    include_bytes!("../demo/7.png"),
    include_bytes!("../demo/8.png"),
    include_bytes!("../demo/9.png"),
    include_bytes!("../demo/10.png"),
    include_bytes!("../demo/11.png"),
    include_bytes!("../demo/12.png"),
];

macro_rules! scenes {
    ($dir:literal) => {
        [
            include_bytes!(concat!("../demo/", $dir, "/1.png")) as &[u8],
            include_bytes!(concat!("../demo/", $dir, "/2.png")) as &[u8],
            include_bytes!(concat!("../demo/", $dir, "/3.png")) as &[u8],
            include_bytes!(concat!("../demo/", $dir, "/4.png")) as &[u8],
            include_bytes!(concat!("../demo/", $dir, "/5.png")) as &[u8],
            include_bytes!(concat!("../demo/", $dir, "/6.png")) as &[u8],
            include_bytes!(concat!("../demo/", $dir, "/7.png")) as &[u8],
            include_bytes!(concat!("../demo/", $dir, "/8.png")) as &[u8],
            include_bytes!(concat!("../demo/", $dir, "/9.png")) as &[u8],
            include_bytes!(concat!("../demo/", $dir, "/10.png")) as &[u8],
            include_bytes!(concat!("../demo/", $dir, "/11.png")) as &[u8],
            include_bytes!(concat!("../demo/", $dir, "/12.png")) as &[u8],
        ]
    };
}
const SETS: [[&[u8]; 12]; 4] = [
    PLATES,
    scenes!("desktop"),
    scenes!("panorama"),
    scenes!("plate"),
];

pub fn preview_plate(layout: usize) -> Vec<u8> {
    SETS[layout][VISIT.load(Ordering::Relaxed) as usize % PLATES.len()].to_vec()
}

pub fn next_plate() -> Vec<u8> {
    let n = VISIT.fetch_add(1, Ordering::Relaxed) as usize;
    SETS[prefs::LAYOUT.load(Ordering::Relaxed) as usize][n % PLATES.len()].to_vec()
}

pub fn choosing() -> bool {
    CHOOSING.load(Ordering::Relaxed)
}

pub fn parse(input: &str) -> Result<Option<String>> {
    let first = input
        .trim_start_matches('\u{feff}')
        .trim()
        .lines()
        .next()
        .unwrap_or("");
    if first.trim() == "demo" {
        Ok(None)
    } else {
        endpoint(first).map(Some)
    }
}

pub fn configured() -> Result<Option<String>> {
    parse(&fs::read_to_string("atlas.txt")?)
}

const DEMO: i32 = 102;
const SERVER: i32 = 103;
const ADDRESS: i32 = 104;

unsafe extern "system" fn dialog(h: HWND, msg: u32, w: WPARAM, _param: LPARAM) -> isize {
    match msg {
        WM_INITDIALOG => {
            let config = fs::read_to_string("atlas.txt").unwrap_or_default();
            let clean = config.trim_start_matches('\u{feff}').trim();
            let demo = clean.is_empty() || matches!(parse(clean), Ok(None));
            let addr = if demo {
                clean.lines().nth(1).unwrap_or("")
            } else {
                clean
            };
            for id in [DEMO, SERVER, IDOK, IDCANCEL] {
                let (title, subtitle) = welcome::copy(id);
                let name = format!("{title} {subtitle}");
                SetDlgItemTextW(h, id, wide(name.trim()).as_ptr());
            }
            SetDlgItemTextW(h, ADDRESS, wide(addr).as_ptr());
            SendDlgItemMessageW(h, ADDRESS, EM_SETLIMITTEXT, 2048, 0);
            for (kind, metric) in [(ICON_SMALL, SM_CXSMICON), (ICON_BIG, SM_CXICON)] {
                let size = GetSystemMetrics(metric);
                let icon = LoadImageW(
                    GetModuleHandleW(null()),
                    1usize as _,
                    IMAGE_ICON,
                    size,
                    size,
                    LR_SHARED,
                );
                SendMessageW(h, WM_SETICON, kind as WPARAM, icon as LPARAM);
            }
            select(h, if demo { DEMO } else { SERVER });
            1
        }
        WM_PAINT => {
            welcome::paint(h);
            1
        }
        WM_DRAWITEM => {
            welcome::draw(h, &*(_param as *const _));
            1
        }
        WM_ERASEBKGND => 1,
        // The dialog manager rescales the font and the window first. Then the pixels are placed.
        WM_DPICHANGED => {
            PostMessageW(h, WM_APP, 0, 0);
            0
        }
        WM_APP => {
            select(h, selected(h));
            1
        }
        WM_COMMAND => {
            let id = (w & 0xffff) as i32;
            match id {
                DEMO | SERVER => {
                    select(h, id);
                }
                // The address card's border follows the field's focus.
                ADDRESS if matches!((w >> 16) as u32, EN_SETFOCUS | EN_KILLFOCUS) => {
                    InvalidateRect(GetDlgItem(h, SERVER), null(), 0);
                }
                IDCANCEL => {
                    EndDialog(h, 0);
                }
                IDOK => {
                    let mut buf = [0u16; 2049];
                    let n =
                        GetDlgItemTextW(h, ADDRESS, buf.as_mut_ptr(), buf.len() as i32) as usize;
                    let raw = String::from_utf16_lossy(&buf[..n]);
                    let addr = raw.trim();
                    let demo = selected(h) == DEMO;
                    let valid = n < buf.len() - 1 && endpoint(addr).is_ok();
                    let settings = if demo {
                        if valid {
                            format!("demo\n{addr}")
                        } else {
                            "demo".to_owned()
                        }
                    } else if valid {
                        addr.to_owned()
                    } else {
                        MessageBoxW(
                            h,
                            wide(label(
                                "Enter a server URL such as http://atlas.local:8185",
                                "Indiquez une adresse comme http://atlas.local:8185",
                            ))
                            .as_ptr(),
                            wide(TITLE).as_ptr(),
                            MB_ICONWARNING,
                        );
                        return 1;
                    };
                    if fs::write("atlas.tmp", settings)
                        .and_then(|_| fs::rename("atlas.tmp", "atlas.txt"))
                        .is_err()
                    {
                        MessageBoxW(
                            h,
                            wide(label(
                                "Move the application to a writable folder.",
                                "Placez l’application dans un dossier accessible en écriture.",
                            ))
                            .as_ptr(),
                            wide(TITLE).as_ptr(),
                            MB_ICONERROR,
                        );
                        return 1;
                    }
                    OFFLINE.store(demo, Ordering::Relaxed);
                    EndDialog(h, 1);
                }
                _ => return 0,
            }
            1
        }
        WM_CLOSE => {
            EndDialog(h, 0);
            1
        }
        _ => 0,
    }
}

pub unsafe fn choose() -> Result<bool> {
    if CHOOSING.swap(true, Ordering::Relaxed) {
        return Ok(false);
    }
    let result = DialogBoxParamW(
        GetModuleHandleW(null()),
        200usize as _,
        null_mut(),
        Some(dialog),
        0,
    );
    CHOOSING.store(false, Ordering::Relaxed);
    if result == -1 {
        return Err(io::Error::last_os_error().into());
    }
    Ok(result == 1)
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn separate_sources() {
        assert_eq!(parse("demo").unwrap(), None);
        assert_eq!(parse("demo\r\nhttp://test.local").unwrap(), None);
        assert_eq!(
            parse("\u{feff}https://example.org/atlas/\r\n")
                .unwrap()
                .unwrap(),
            "https://example.org/atlas/collage.png"
        );
        for bad in [
            "",
            "broken",
            "http://user:pass@example.org",
            "http://bad name",
            "https://a?token=t",
        ] {
            assert!(parse(bad).is_err());
        }
    }
    #[test]
    fn local_illustrations() {
        for png in SETS.into_iter().flatten() {
            let decoded = image::load_from_memory(png).unwrap();
            assert_eq!((decoded.width(), decoded.height()), (1600, 900));
        }
        let first = next_plate();
        for _ in 1..PLATES.len() {
            assert_ne!(first, next_plate());
        }
        assert_eq!(first, next_plate());
    }
}
