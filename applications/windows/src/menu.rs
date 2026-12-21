//! Native tray popup. State is copied before Win32 calls that may reenter the window procedure.
use super::*;
use canvas::*;
use std::cell::Cell;
use windows_sys::Win32::Graphics::Gdi::*;
#[path = "layouts.rs"]
mod layouts;
const W: i32 = 354;
const H: i32 = 407;
const R: Ordering = Ordering::Relaxed;
#[derive(Clone, Copy, Default)]
struct Popup {
    hwnd: HWND,
    owner: HWND,
    prefs: bool,
    gallery: bool,
    layout: usize,
    hover: i32,
    previous: i32,
    keyboard: bool,
    opened: u64,
    closing: Option<u64>,
    close_alpha: f32,
    opacity: u8,
    hovered: u64,
    switched: u64,
    selected: u64,
    from: f32,
    option: i32,
    flip: u64,
    animated: bool,
    w: i32,
    h: i32,
}
thread_local! {
 static UI:Cell<Popup>=Cell::new(Popup::default());
 static LAST:Cell<(u16,u16)>=const{Cell::new((99,0))};
}
pub unsafe fn init(owner: HWND) -> Result<()> {
    let name = wide("BirdyGoPopup");
    let mut class: WNDCLASSW = std::mem::zeroed();
    class.hInstance = GetModuleHandleW(null());
    class.lpszClassName = name.as_ptr();
    class.lpfnWndProc = Some(handler);
    class.hCursor = LoadCursorW(null_mut(), IDC_ARROW);
    RegisterClassW(&class);
    let hwnd = CreateWindowExW(
        WS_EX_LAYERED | WS_EX_TOOLWINDOW,
        name.as_ptr(),
        wide(TITLE).as_ptr(),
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
    if hwnd.is_null() {
        return Err(io::Error::last_os_error().into());
    }
    UI.set(Popup {
        hwnd,
        owner,
        ..Default::default()
    });
    Ok(())
}
pub unsafe fn completed() {
    let mut t: SYSTEMTIME = std::mem::zeroed();
    windows_sys::Win32::System::SystemInformation::GetLocalTime(&mut t);
    LAST.set((t.wHour, t.wMinute));
    let h = UI.get().hwnd;
    if !h.is_null() && IsWindowVisible(h) != 0 {
        InvalidateRect(h, null(), 0);
    }
}
fn choice(prefs: bool) -> f32 {
    if prefs {
        prefs::SPEEDS
            .iter()
            .position(|v| *v == prefs::DURATION.load(R))
    } else {
        PERIODS.iter().position(|v| *v == PERIOD.load(R))
    }
    .unwrap_or(0) as f32
}
fn item(p: bool, x: i32, y: i32) -> i32 {
    if !(12..W - 12).contains(&x) {
        return -1;
    }
    match (p, y) {
        (false, 85..=127) => 0,
        (false, 128..=170) => 1,
        (false, 221..=261) if (22..332).contains(&x) => 2 + (x - 22) * 5 / 310,
        (false, 270..=312) => 7,
        (false, 313..=355) => 8,
        (false, 356..=398) => 9,
        (true, 9..=59) => 0,
        (true, 75..=203) => 1 + (y - 75) / 43,
        (true, 245..=285) if (22..332).contains(&x) => 4 + (x - 22) * 3 / 310,
        (true, 305..=350) => 7,
        (true, 351..=395) => 8,
        _ => -1,
    }
}
pub unsafe fn open() {
    if IsWindowVisible(UI.get().hwnd) == 0 {
        toggle();
    }
}
pub unsafe fn toggle() {
    let old = UI.get();
    if IsWindowVisible(old.hwnd) != 0 {
        close();
        return;
    }
    let mut pt = POINT { x: 0, y: 0 };
    GetCursorPos(&mut pt);
    let mut mi: MONITORINFO = std::mem::zeroed();
    mi.cbSize = std::mem::size_of_val(&mi) as u32;
    let bounds = if GetMonitorInfoW(MonitorFromPoint(pt, MONITOR_DEFAULTTONEAREST), &mut mi) != 0 {
        mi.rcWork
    } else {
        area()
    };
    let scale = (GetDpiForWindow(old.hwnd) as f32 / 96.)
        .min((bounds.right - bounds.left - 20) as f32 / W as f32)
        .min((bounds.bottom - bounds.top - 20) as f32 / H as f32);
    let w = (W as f32 * scale) as i32;
    let h = (H as f32 * scale) as i32;
    let x = (pt.x - w / 2).clamp(bounds.left + 8, bounds.right - w - 8);
    let y = if pt.y < bounds.top + 60 {
        bounds.top + 10
    } else {
        (pt.y - h - 10).clamp(bounds.top + 8, bounds.bottom - h - 10)
    };
    let ui = Popup {
        hwnd: old.hwnd,
        owner: old.owner,
        opened: now(),
        animated: prefs::animated(),
        hover: -1,
        previous: -1,
        option: -1,
        from: choice(false),
        w,
        h,
        ..Default::default()
    };
    UI.set(ui);
    // Keep the redirected surface at its final size throughout the fade.
    position(
        ui.hwnd,
        x,
        y,
        w,
        h,
        w * 20 / W,
        if ui.animated { 0. } else { 0.98 },
    );
    UpdateWindow(ui.hwnd);
    UI.set(Popup {
        opened: now(),
        ..ui
    });
    SetForegroundWindow(ui.hwnd);
    windows_sys::Win32::UI::Input::KeyboardAndMouse::SetFocus(ui.hwnd);
    SetTimer(ui.hwnd, TICK, 10, None);
}
unsafe fn close() {
    let mut ui = UI.get();
    if ui.closing.is_some() {
        return;
    }
    let t = now();
    ui.close_alpha = ease((t - ui.opened) as f32 / 520.);
    ui.closing = Some(t);
    UI.set(ui);
    SetTimer(ui.hwnd, TICK, 10, None);
}
unsafe fn frame(mut ui: Popup) {
    let t = now();
    let a = if let Some(c) = ui.closing {
        if t - c >= 350 || !ui.animated {
            KillTimer(ui.hwnd, TICK);
            ShowWindow(ui.hwnd, SW_HIDE);
            return;
        }
        ui.close_alpha * (1. - ease((t - c) as f32 / 350.))
    } else if ui.animated {
        ease((t - ui.opened) as f32 / 520.)
    } else {
        1.
    };
    let opacity = (a * 245.).round() as u8;
    if opacity != ui.opacity {
        ui.opacity = opacity;
        UI.set(ui);
        SetLayeredWindowAttributes(ui.hwnd, 0, opacity, LWA_ALPHA);
    }
    if ui.closing.is_some() {
        return;
    }
    let last = ui.hovered.max(ui.switched).max(ui.selected).max(ui.flip);
    if last != 0 {
        InvalidateRect(ui.hwnd, null(), 0);
    }
    if !ui.animated || t - last.max(ui.opened) > 550 {
        UI.set(Popup {
            hovered: 0,
            switched: 0,
            selected: 0,
            flip: 0,
            ..ui
        });
        KillTimer(ui.hwnd, TICK);
    }
}
unsafe fn hover(mut ui: Popup, index: i32, key: bool) {
    if index == ui.hover && key == ui.keyboard {
        return;
    }
    ui.previous = ui.hover;
    ui.hover = index;
    ui.hovered = now();
    ui.keyboard = key;
    UI.set(ui);
    SetTimer(ui.hwnd, TICK, 10, None);
}
fn flags() -> [&'static std::sync::atomic::AtomicBool; 3] {
    [&prefs::MOTION, &prefs::BARS, &prefs::QUIET]
}
unsafe fn activate(mut ui: Popup, i: i32) {
    if ui.closing.is_some() || i < 0 {
        return;
    }
    let t = now();
    if ui.gallery || (!ui.prefs && i == 1) {
        if !ui.gallery {
            ui.gallery = true;
            ui.layout = prefs::LAYOUT.load(R) as usize;
            layouts::request(ui.hwnd, ui.layout);
        } else if i == 0 {
            ui.gallery = false;
        } else if i == 5 {
            if !layouts::ready() || STATUS.get().busy() {
                return;
            }
            let old = prefs::LAYOUT.swap(ui.layout as u32, R);
            if prefs::save().is_err() {
                prefs::LAYOUT.store(old, R);
                MessageBoxW(
                    ui.hwnd,
                    wide(label(
                        "Cannot save layout",
                        "Impossible de sauvegarder la disposition",
                    ))
                    .as_ptr(),
                    wide(TITLE).as_ptr(),
                    MB_ICONERROR,
                );
                return;
            }
            close();
            begin(ui.owner, true, false);
            return;
        } else if (1..=4).contains(&i) {
            ui.layout = (i - 1) as usize;
            layouts::request(ui.hwnd, ui.layout);
        }
        ui.hover = -1;
        ui.previous = -1;
        UI.set(ui);
        InvalidateRect(ui.hwnd, null(), 0);
        return;
    }
    let ok = match (ui.prefs, i) {
        (false, 0) | (true, 7 | 8) => {
            close();
            begin(ui.owner, i != 7, i == 8);
            return;
        }
        (false, 8) => {
            if STATUS.get().busy() {
                feedback::open(ui.owner);
                return;
            }
            close();
            match source::choose() {
                Ok(true) => begin(ui.owner, true, false),
                Ok(false) => {}
                Err(e) => {
                    MessageBoxW(
                        ui.owner,
                        wide(&e.to_string()).as_ptr(),
                        wide(TITLE).as_ptr(),
                        MB_ICONERROR,
                    );
                }
            }
            return;
        }
        (false, 9) => {
            DestroyWindow(ui.hwnd);
            DestroyWindow(ui.owner);
            return;
        }
        (false, 7) | (true, 0) => {
            ui.prefs = !ui.prefs;
            ui.previous = -1;
            ui.hover = -1;
            ui.switched = t;
            ui.from = choice(ui.prefs);
            ui.selected = 0;
            ui.option = -1;
            true
        }
        (false, 2..=6) => {
            ui.from = choice(false);
            ui.selected = t;
            let n = PERIODS[(i - 2) as usize];
            if fs::write("minutes.txt", n.to_string()).is_ok() {
                PERIOD.store(n, R);
                SetTimer(ui.owner, 1, n * 60000, None);
                true
            } else {
                false
            }
        }
        (true, 1..=3) => {
            ui.option = i;
            ui.flip = t;
            let flag = flags()[(i - 1) as usize];
            flag.fetch_xor(true, R);
            if prefs::save().is_err() {
                flag.fetch_xor(true, R);
                false
            } else {
                true
            }
        }
        (true, 4..=6) => {
            ui.from = choice(true);
            ui.selected = t;
            let old = prefs::DURATION.swap(prefs::SPEEDS[(i - 4) as usize], R);
            if prefs::save().is_err() {
                prefs::DURATION.store(old, R);
                false
            } else {
                true
            }
        }
        _ => return,
    };
    ui.animated = prefs::animated();
    UI.set(ui);
    SetTimer(ui.hwnd, TICK, 10, None);
    if !ok {
        MessageBoxW(
            ui.hwnd,
            wide(label(
                "Cannot save preferences",
                "Impossible d’enregistrer les préférences",
            ))
            .as_ptr(),
            wide(TITLE).as_ptr(),
            MB_ICONERROR,
        );
    }
}
unsafe extern "system" fn handler(h: HWND, msg: u32, w: WPARAM, l: LPARAM) -> LRESULT {
    let ui = UI.get();
    let hit = || {
        let x = (l as i16 as i32) * W / ui.w.max(1);
        let y = ((l >> 16) as i16 as i32) * H / ui.h.max(1);
        if ui.gallery {
            layouts::hit(x, y)
        } else {
            item(ui.prefs, x, y)
        }
    };
    match msg {
        WM_PAINT => Canvas::paint(h, W, H, |c| draw(c, ui, now())),
        WM_TIMER if w == TICK => frame(ui),
        WM_ACTIVATE if w & 65535 == 0 && !ui.hwnd.is_null() => close(),
        WM_MOUSEMOVE => {
            hover(ui, hit(), false);
            let mut track = windows_sys::Win32::UI::Input::KeyboardAndMouse::TRACKMOUSEEVENT {
                cbSize: std::mem::size_of::<
                    windows_sys::Win32::UI::Input::KeyboardAndMouse::TRACKMOUSEEVENT,
                >() as _,
                dwFlags: 2,
                hwndTrack: h,
                dwHoverTime: 0,
            };
            windows_sys::Win32::UI::Input::KeyboardAndMouse::TrackMouseEvent(&mut track);
        }
        0x02a3 => hover(ui, -1, false),
        WM_LBUTTONUP => activate(ui, hit()),
        WM_KEYDOWN => {
            let n = if ui.gallery {
                6
            } else if ui.prefs {
                9
            } else {
                10
            };
            match w {
                27 => close(),
                13 | 32 => activate(ui, ui.hover),
                37 | 38 => hover(ui, if ui.hover <= 0 { n - 1 } else { ui.hover - 1 }, true),
                9 | 39 | 40 => hover(ui, (ui.hover + 1) % n, true),
                _ => {}
            }
        }
        WM_CLOSE => close(),
        _ => return DefWindowProcW(h, msg, w, l),
    }
    0
}
fn draw(c: &Canvas, ui: Popup, t: u64) {
    if ui.gallery {
        return layouts::draw(c, ui);
    }
    let progress = |start: u64, ms: f32| {
        if ui.animated && start != 0 {
            ease(t.saturating_sub(start) as f32 / ms)
        } else {
            1.
        }
    };
    let hover = progress(ui.hovered, 280.);
    let panel = progress(ui.switched, 450.);
    let tone = |col| blend(BG, col, panel);
    let highlight = |i, x, y, w, h| {
        let v = if i == ui.hover {
            hover
        } else if i == ui.previous {
            1. - hover
        } else {
            0.
        };
        if v > 0. {
            c.round(
                x,
                y,
                w,
                h,
                9,
                blend(BG, if ui.keyboard { 0x305463 } else { 0x2d4051 }, v),
            )
        }
    };
    let rule = |y| c.rect(15, y, 324, 1, 0x354455);
    let row = |i, y, icon: Glyph, title: &str, color| {
        highlight(i, 12, y, 330, 42);
        c.icon(icon, 33, y + 21, tone(if i == 0 { color } else { SOFT }));
        c.text(57, y + 11, 14, i == 0, tone(color), title);
    };
    let track = |y: i32, values: &[&str], first: i32| {
        let step = 310. / values.len() as f32;
        c.round(22, y, 310, 40, 11, 0x101e2d);
        let at = choice(ui.prefs);
        let pos = ui.from + (at - ui.from) * progress(ui.selected, 480.);
        for i in 0..values.len() {
            highlight(
                first + i as i32,
                26 + (i as f32 * step) as i32,
                y + 4,
                step as i32 - 8,
                32,
            );
        }
        let x = 26 + (pos * step).round() as i32;
        c.round(x, y + 4, step as i32 - 8, 32, 8, 0x396871);
        c.round(x + 1, y + 5, step as i32 - 10, 30, 7, 0x204c57);
        for (i, s) in values.iter().enumerate() {
            let center = 22 + ((i as f32 + 0.5) * step).round() as i32;
            c.text(
                center - ((s.len() * 7) / 2) as i32,
                y + 11,
                13,
                true,
                tone(if i == at as usize { TEAL } else { SOFT }),
                s,
            );
        }
    };
    if ui.prefs {
        highlight(0, 14, 15, 36, 36);
        c.icon(Glyph::Left, 32, 33, tone(WHITE));
        c.text(
            58,
            21,
            17,
            true,
            tone(WHITE),
            label("Preferences", "Préférences"),
        );
        rule(66);
        let titles = [
            label("Animations", "Animations"),
            label("Animate tray icon", "Animer l’icône de la barre"),
            label("Silent auto refresh", "Actualisations auto silencieuses"),
        ];
        for (i, name) in titles.iter().enumerate() {
            let id = i as i32 + 1;
            let y = 75 + i as i32 * 43;
            highlight(id, 12, y, 330, 42);
            c.text(23, y + 11, 14, false, tone(WHITE), name);
            let on = flags()[i].load(R);
            let q = if ui.option == id {
                progress(ui.flip, 280.)
            } else {
                1.
            };
            let n = if on { q } else { 1. - q };
            c.round(296, y + 11, 34, 20, 10, tone(blend(0x56626e, TEAL, n)));
            c.smooth_rect(299. + 14. * n, y + 14, 14, 14, 7, tone(blend(WHITE, BG, n)));
        }
        rule(211);
        c.text(
            23,
            219,
            13,
            false,
            tone(SOFT),
            label("Fade duration", "Durée du fondu"),
        );
        track(
            245,
            &[
                label("1.2 s", "1,2 s"),
                label("1.8 s", "1,8 s"),
                label("2.4 s", "2,4 s"),
            ],
            4,
        );
        rule(296);
        row(
            7,
            305,
            Glyph::Clock,
            label("Test auto refresh", "Tester le mode automatique"),
            WHITE,
        );
        row(
            8,
            351,
            Glyph::Layers,
            label("Preview fade", "Simuler le fondu"),
            WHITE,
        );
        return;
    }
    c.logo(18, 14, 46);
    c.text(74, 14, 18, true, WHITE, "BirdyGo Atlas");
    c.round(273, 24, 61, 24, 7, 0x324555);
    c.text(
        286,
        28,
        12,
        false,
        SOFT,
        concat!("v", env!("CARGO_PKG_VERSION")),
    );
    let s = STATUS.get();
    let (h, m) = LAST.get();
    let state = if s.busy() || s.error() || h == 99 {
        s.text().to_string()
    } else {
        format!("{} · {h:02}:{m:02}", label("Up to date", "À jour"))
    };
    c.round(75, 48, 6, 6, 3, if s.error() { AMBER } else { TEAL });
    c.text(88, 42, 13, false, SOFT, &state);
    rule(76);
    let angle = if ui.hover == 0 {
        hover
    } else if ui.previous == 0 {
        1. - hover
    } else {
        0.
    };

    row(
        0,
        85,
        Glyph::Refresh(angle),
        label("Refresh now", "Actualiser maintenant"),
        TEAL,
    );
    row(
        1,
        128,
        Glyph::Layers,
        label("Wallpaper layout", "Disposition du fond"),
        WHITE,
    );
    c.icon(Glyph::Right, 321, 149, tone(SOFT));
    rule(178);
    c.text(
        23,
        192,
        13,
        false,
        tone(SOFT),
        label("Refresh interval", "Fréquence d’actualisation"),
    );
    c.text(306, 192, 13, false, tone(SOFT), "min");
    track(221, &["1", "5", "15", "30", "60"], 2);
    row(
        7,
        270,
        Glyph::Sliders,
        label("Preferences", "Préférences"),
        WHITE,
    );
    c.icon(Glyph::Right, 321, 291, tone(SOFT));
    let title = if source::OFFLINE.load(R) {
        label("Source · Offline demo", "Source · Démo hors ligne")
    } else {
        label("Source · My Atlas", "Source · Mon Atlas")
    };
    row(8, 313, Glyph::Layers, title, WHITE);
    c.icon(Glyph::Right, 321, 334, tone(SOFT));
    row(9, 356, Glyph::Power, label("Quit", "Quitter"), WHITE);
}

#[test]
fn hit_targets() {
    for (i, x) in [53, 115, 177, 239, 301].into_iter().enumerate() {
        assert_eq!(item(false, x, 240), i as i32 + 2);
    }
    for (i, x) in [73, 177, 280].into_iter().enumerate() {
        assert_eq!(item(true, x, 265), i as i32 + 4);
    }
    assert_eq!(item(false, 10, 120), -1);
    assert_eq!(item(false, 150, 291), 7);
    assert_eq!(item(true, 144, 175), 3);
    assert_eq!(item(false, 80, 334), 8);
    assert_eq!(item(false, 80, 377), 9);
}

#[test]
fn selection_frames_keep_all_menu_icons() {
    unsafe {
        let screen = GetDC(null_mut());
        assert!(!screen.is_null());
        for dpi in [96, 120, 144, 192] {
            let px = |v: i32| (v * dpi + 48) / 96;
            for (previous, hover) in [(0, 1), (1, 4), (4, 7), (7, 8), (8, 0)] {
                let ui = Popup {
                    animated: true,
                    previous,
                    hover,
                    hovered: 100,
                    selected: 100,
                    from: 1.,
                    ..Default::default()
                };
                for t in [100, 240, 380, 580] {
                    let mut published = false;
                    Canvas::compose(
                        screen,
                        W,
                        H,
                        W * dpi / 96,
                        H * dpi / 96,
                        |c| draw(c, ui, t),
                        |frame| {
                            // Only sample the off-screen menu, before the final BitBlt.
                            for (x, y) in [
                                (33, 106),
                                (33, 149),
                                (33, 291),
                                (321, 291),
                                (33, 334),
                                (33, 377),
                            ] {
                                let visible = (-3..=3).any(|dy| {
                                    (px(x - 11)..=px(x + 11)).any(|col| {
                                        let p = GetPixel(frame, col, px(y) + dy);
                                        p != CLR_INVALID && (p >> 8) & 255 > 140
                                    })
                                });
                                assert!(
                                    visible,
                                    "missing icon at {x},{y} for {dpi} DPI on tick {t}"
                                );
                            }
                            // Sample the action text separately from its icon.
                            let ink = (px(95)..px(118)).any(|y| {
                                (px(57)..px(90)).any(|x| {
                                    let p = GetPixel(frame, x, y);
                                    p != CLR_INVALID && (p >> 8) & 255 > 160
                                })
                            });
                            assert!(ink, "missing action text at {dpi} DPI on tick {t}");
                            published = true;
                        },
                    );
                    assert!(published);
                }
            }
        }
        ReleaseDC(null_mut(), screen);
    }
}
