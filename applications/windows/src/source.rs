// Configuration lives next to the executable. Existing one-line server URLs still work.
use super::*;
use std::sync::atomic::AtomicBool;
#[path = "welcome.rs"]
mod welcome;
use windows_sys::Win32::{Graphics::Gdi::InvalidateRect, UI::Controls::EM_SETLIMITTEXT};

unsafe fn selected(h: HWND) -> i32 {
    GetWindowLongPtrW(h, GWLP_USERDATA) as i32
}
unsafe fn select(h: HWND, id: i32) {
    SetWindowLongPtrW(h, GWLP_USERDATA, id as isize);
    ShowWindow(
        GetDlgItem(h, ADDRESS),
        if id == SERVER { SW_SHOW } else { SW_HIDE },
    );
    for win in [h, GetDlgItem(h, DEMO), GetDlgItem(h, SERVER)] {
        InvalidateRect(win, null(), 0);
    }
}
pub static OFFLINE: AtomicBool = AtomicBool::new(false);
static CHOOSING: AtomicBool = AtomicBool::new(false);
static VISIT: AtomicU32 = AtomicU32::new(0);
const PLATES: [&[u8]; 6] = [
    include_bytes!("../demo/1.png"),
    include_bytes!("../demo/2.png"),
    include_bytes!("../demo/3.png"),
    include_bytes!("../demo/4.png"),
    include_bytes!("../demo/5.png"),
    include_bytes!("../demo/6.png"),
];

pub fn next_plate() -> Vec<u8> {
    let n = VISIT.fetch_add(1, Ordering::Relaxed) as usize;
    PLATES[n % PLATES.len()].to_vec()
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
            for (id, text) in [
                (
                    DEMO,
                    label(
                        "Offline demo  ·  Six simulated bird visits",
                        "Démo hors ligne  ·  Six scènes d’oiseaux simulées",
                    ),
                ),
                (
                    SERVER,
                    label(
                        "My Atlas  ·  Use my server",
                        "Mon Atlas  ·  Utiliser mon serveur",
                    ),
                ),
                (ADDRESS, addr),
                (IDOK, label("Apply wallpaper", "Appliquer au bureau")),
                (IDCANCEL, label("Cancel", "Annuler")),
            ] {
                SetDlgItemTextW(h, id, wide(text).as_ptr());
            }
            SendDlgItemMessageW(h, ADDRESS, EM_SETLIMITTEXT, 2048, 0);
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
        WM_COMMAND => {
            let id = (w & 0xffff) as i32;
            match id {
                DEMO | SERVER => {
                    select(h, id);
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
        for png in PLATES {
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
