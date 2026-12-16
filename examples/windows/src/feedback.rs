use super::*;
use std::cell::Cell;
use windows_sys::Win32::Graphics::Gdi::*;

#[derive(Clone, Copy, PartialEq, Debug)]
#[repr(usize)]
pub enum State {
    Download,
    Preparing,
    Applied,
    Same,
    Failed,
    Offline,
    Demo,
    Finished,
    Unavailable,
}
use State::*;
impl State {
    pub fn error(self) -> bool {
        matches!(self, Failed | Offline | Unavailable)
    }
    pub fn busy(self) -> bool {
        matches!(self, Download | Preparing | Demo)
    }
    pub fn text(self) -> &'static str {
        match self {
            Download => label("Downloading collage…", "Téléchargement du collage…"),
            Preparing => label("Preparing wallpaper…", "Préparation du fond d’écran…"),
            Applied => label("Wallpaper updated", "Fond d’écran actualisé"),
            Same => label("Checked · no change", "Vérifié · image déjà à jour"),
            Offline => label("Server offline", "Serveur hors ligne"),
            Failed => label("Refresh failed", "Échec de l’actualisation"),
            Demo => label("Fade preview…", "Aperçu du fondu…"),
            Finished => label("Preview complete", "Aperçu terminé"),
            Unavailable => label("Fade unavailable", "Fondu indisponible"),
        }
    }
}
thread_local! {
    pub static STATUS:Cell<State>=const {Cell::new(Download)};
}

use canvas::*;
#[derive(Clone, Copy, Default)]
struct Card {
    opened: u64,
    changed: u64,
    closed: Option<u64>,
    paused: u64,
    last: u64,
    previous: Option<State>,
    active: bool,
    animated: bool,
    total: u32,
    bytes: usize,
    shown: f32,
    x: i32,
    y: i32,
    dpi: i32,
}
thread_local! {static CARD:Cell<Card>=Cell::new(Card::default());}
fn accent(s: State) -> u32 {
    if s.error() {
        AMBER
    } else if s == Demo || s == Preparing {
        0xffda78
    } else {
        TEAL
    }
}
pub unsafe fn reset(hwnd: HWND, s: State) {
    dismiss(hwnd, true);
    CARD.set(Card {
        previous: Some(s),
        ..Default::default()
    });
}
pub unsafe fn open(hwnd: HWND) {
    let mut a = CARD.get();
    let bounds = area();
    a.animated = prefs::animated();
    a.dpi = GetDpiForWindow(hwnd) as i32;
    let px = |n: i32| (n * a.dpi + 48) / 96;
    a.x = bounds.right - px(368);
    a.y = bounds.bottom - px(96);
    a.opened = now();
    a.last = a.opened;
    a.active = true;
    a.closed = None;
    CARD.set(a);
    position(
        hwnd,
        a.x,
        a.y,
        px(352),
        px(80),
        px(16),
        if a.animated { 0. } else { 1. },
    );
    SetTimer(hwnd, TICK, 16, None);
}
pub unsafe fn dismiss(hwnd: HWND, immediate: bool) {
    let mut a = CARD.get();
    if immediate || !a.animated {
        KillTimer(hwnd, TICK);
        a.active = false;
        ShowWindow(hwnd, SW_HIDE);
    } else if a.closed.is_none() {
        a.closed = Some(now())
    }
    CARD.set(a);
}
pub fn progress(_hwnd: HWND, bytes: usize, total: u32) {
    let mut a = CARD.get();
    a.bytes = bytes;
    a.total = total;
    CARD.set(a);
}
pub fn change(_hwnd: HWND, s: State) {
    let mut a = CARD.get();
    a.previous = Some(STATUS.replace(s));
    a.changed = now();
    a.paused = 0;
    if s == Preparing {
        a.shown = 100.;
    }
    CARD.set(a);
}
pub unsafe fn tick(hwnd: HWND) {
    let mut a = CARD.get();
    if !a.active {
        return;
    }
    let t = now();
    let dt = t - a.last;
    a.last = t;
    let state = STATUS.get();
    let mut p = POINT { x: 0, y: 0 };
    GetCursorPos(&mut p);
    let mut r = std::mem::zeroed();
    GetWindowRect(hwnd, &mut r);
    if !state.busy() && PtInRect(&r, p) != 0 {
        a.paused += dt;
    }
    if !state.busy() && t - a.changed >= 4800 + a.paused && a.closed.is_none() {
        a.closed = Some(t)
    }
    let v = if let Some(closed) = a.closed {
        if !a.animated || t - closed >= 550 {
            dismiss(hwnd, true);
            return;
        }
        1. - ease((t - closed) as f32 / 550.)
    } else if a.animated {
        ease((t - a.opened) as f32 / 580.)
    } else {
        1.
    };
    if t - a.opened < 700 || a.closed.is_some() {
        let y = a.y + ((1. - v) * 5. * a.dpi as f32 / 96.).round() as i32;
        SetWindowPos(
            hwnd,
            null_mut(),
            a.x,
            y,
            0,
            0,
            SWP_NOACTIVATE | SWP_NOSIZE | SWP_NOZORDER,
        );
        SetLayeredWindowAttributes(hwnd, 0, (v * 251.) as u8, LWA_ALPHA);
    }
    if let Some(target) = percent(a.bytes, a.total) {
        // Interpolate only up to the latest measured transfer position.
        let target = target as f32;
        if !a.animated || target - a.shown < 0.4 {
            a.shown = target
        } else {
            a.shown += (target - a.shown) * (1. - (-(dt as f32) / 75.).exp());
        }
    }
    CARD.set(a);
    if t - a.changed < 1100 || t - a.opened < 800 || state == Download {
        InvalidateRect(hwnd, null(), 0);
    }
}
fn draw(c: &Canvas, a: Card, s: State, t: u64) {
    let elapsed = if a.animated {
        (t - a.changed) as f32
    } else {
        1200.
    };
    let prev = a.previous.unwrap_or(s);
    let q = ease(elapsed / 660.);
    let ink = blend(accent(prev), accent(s), q);
    c.rect(0, 0, 3, 80, ink);
    c.logo(18, 20, 40);
    c.text(70, 16, 16, true, WHITE, "BirdyGo Atlas");
    let (text, opacity) = if prev == s {
        (s, 1.)
    } else if elapsed < 320. {
        (prev, 1. - ease(elapsed / 320.))
    } else {
        (s, ease((elapsed - 320.) / 530.))
    };
    c.text(70, 42, 14, false, blend(BG, 0xd4dfe6, opacity), text.text());
    let progress = if s == Download {
        1.
    } else if prev == Download {
        1. - ease(elapsed / 380.)
    } else {
        0.
    };
    if progress > 0. {
        let known = percent(a.bytes, a.total).is_some();
        let value = if known {
            format!("{} %", a.shown.floor() as u32)
        } else if a.bytes == 0 {
            String::new()
        } else {
            format!("{} {}", a.bytes / 1024, label("KB", "Ko"))
        };
        c.text(
            333 - value.chars().count() as i32 * 8,
            17,
            14,
            true,
            blend(BG, 0xa7eae0, progress),
            &value,
        );
        c.rect(0, 75, 352, 5, blend(0x111e2f, 0x324657, progress));
        if known {
            let w = (352. * a.shown / 100.).round() as i32;
            for x in 0..w {
                let base = blend(0x1594a3, 0x72ded0, x as f32 / w as f32);
                let edge = ease(1. - (w - x) as f32 / 48.);
                c.rect(
                    x,
                    75,
                    1,
                    5,
                    blend(0x111e2f, blend(base, 0xdcfff8, edge), progress),
                );
            }
        }
    }
    let end = blend(BG, ink, ease((elapsed - 200.) / 600.));
    if s == Offline {
        c.line(
            &[(316, 36), (313, 40), (314, 44), (317, 46), (328, 46)],
            end,
        );
        c.line(
            &[
                (318, 33),
                (322, 32),
                (325, 34),
                (326, 38),
                (330, 39),
                (331, 42),
                (330, 44),
            ],
            end,
        );
        c.line(&[(313, 31), (331, 49)], end);
    } else if s.error() {
        c.line(&[(322, 32), (322, 42)], end);
        c.round(321, 45, 3, 3, 2, end)
    } else if !s.busy() {
        let k = ease((elapsed - 130.) / 650.) * 3.;
        let first = k.min(1.);
        c.line(
            &[
                (314, 40),
                (314 + (5. * first) as i32, 40 + (5. * first) as i32),
            ],
            end,
        );
        if k > 1. {
            c.line(
                &[
                    (319, 45),
                    (319 + (5. * (k - 1.)) as i32, 45 - (5.5 * (k - 1.)) as i32),
                ],
                end,
            );
        }
    }
}
pub unsafe fn paint(hwnd: HWND) {
    Canvas::paint(hwnd, 352, 80, |c| draw(c, CARD.get(), STATUS.get(), now()));
}
#[test]
fn all_four_corners_are_clipped_at_each_scale() {
    unsafe {
        for scale in [1, 2, 3] {
            let (w, h) = (352 * scale, 80 * scale);
            let r = CreateRoundRectRgn(0, 0, w + 1, h + 1, 32 * scale, 32 * scale);
            assert!(!r.is_null());
            for x in [0, w - 1] {
                for y in [0, h - 1] {
                    assert_eq!(PtInRegion(r, x, y), 0);
                }
                assert_ne!(PtInRegion(r, x, h / 2), 0);
            }
            assert_ne!(PtInRegion(r, w / 2, h / 2), 0);
            DeleteObject(r);
        }
    }
}
#[test]
fn only_progress_states_keep_the_card_open() {
    for s in [Download, Preparing, Demo] {
        assert!(s.busy());
    }
    for s in [Same, Applied, Failed, Finished, Unavailable] {
        assert!(!s.busy());
    }
    assert_ne!(Same.text(), Applied.text());
}
