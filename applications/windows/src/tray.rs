use super::*;
use canvas::now;
use std::cell::Cell;
pub const TIMER: usize = 12;
#[derive(Clone, Copy)]
pub enum Motion {
    Click,
    Loading,
    Success,
    Error,
}
thread_local! {
    static ACTIVE:Cell<(Motion,u64)>=const{Cell::new((Motion::Click,0))};
    static LAST:Cell<usize>=const{Cell::new(32)};
}
pub unsafe fn play(hwnd: HWND, motion: Motion) {
    ACTIVE.set((motion, now()));
    SetTimer(hwnd, TIMER, 80, None);
    step(hwnd);
}
pub unsafe fn step(hwnd: HWND) {
    let (mode, start) = ACTIVE.get();
    let dt = now() - start;
    let frame = if prefs::animated() && prefs::BARS.load(Ordering::Relaxed) {
        match mode {
            Motion::Loading if STATUS.get().busy() => (dt / 130 % 16) as usize,
            Motion::Click if dt < 440 => {
                16 + (7. * (1. - (dt as f32 / 220. - 1.).abs())).round() as usize
            }
            Motion::Success | Motion::Error if dt < 1250 => {
                let base = if matches!(mode, Motion::Success) {
                    24
                } else {
                    28
                };
                base + (3. * (1. - (dt as f32 / 625. - 1.).abs())).round() as usize
            }
            _ => 32,
        }
    } else {
        32
    };
    if frame == 32 {
        KillTimer(hwnd, TIMER);
    }
    if LAST.replace(frame) == frame {
        return;
    }
    if frame == 32 {
        notify(hwnd, NIM_MODIFY, null_mut());
        return;
    }
    // 32 frames of the original logo: wing motion, press, teal and amber halos.
    thread_local! {static SHEET:image::RgbaImage=image::load_from_memory(include_bytes!("../tray.png")).unwrap().into_rgba8();}
    let mut pixels = [0u32; 1024];
    SHEET.with(|sheet| {
        for (i, p) in pixels.iter_mut().enumerate() {
            let [r, g, b, a] = sheet
                .get_pixel((frame * 32 + i % 32) as u32, (i / 32) as u32)
                .0;
            let channel = |v: u8| v as u32 * a as u32 / 255;
            *p = ((a as u32) << 24) | (channel(r) << 16) | (channel(g) << 8) | channel(b);
        }
    });
    let icon = CreateIcon(
        null_mut(),
        32,
        32,
        1,
        32,
        [0u8; 128].as_ptr(),
        pixels.as_ptr() as _,
    );
    if !icon.is_null() {
        notify(hwnd, NIM_MODIFY, icon);
        DestroyIcon(icon);
    }
}
