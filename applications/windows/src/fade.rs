//! Full-screen transitions stay behind Explorer's icons. Manual previews
//! also get a small click-through thumbnail beside the notification.
use super::*;
use std::time::{Duration, Instant};
use windows_sys::Win32::Graphics::Gdi::*;

// Paint once into a redirected surface. The compositor only needs a new
// opacity on each frame, even on a multi-megapixel desktop.
unsafe extern "system" fn paint(h: HWND, msg: u32, w: WPARAM, l: LPARAM) -> LRESULT {
    if msg != WM_PAINT {
        return DefWindowProcW(h, msg, w, l);
    }
    let mut ps = std::mem::zeroed();
    let dst = BeginPaint(h, &mut ps);
    let src = GetWindowLongPtrW(h, GWLP_USERDATA) as HDC;
    let r = ps.rcPaint;
    if !src.is_null() {
        BitBlt(
            dst,
            r.left,
            r.top,
            r.right - r.left,
            r.bottom - r.top,
            src,
            r.left,
            r.top,
            SRCCOPY,
        );
    }
    EndPaint(h, &ps);
    0
}

pub struct Fade {
    layer: HWND,
    dc: HDC,
    bitmap: HBITMAP,
    original: HGDIOBJ,
}

impl Fade {
    pub fn start(old: &[u8], w: u32, h: u32) -> Option<Self> {
        Self::layer(Some(old), w, h)
    }
    fn layer(old: Option<&[u8]>, w: u32, h: u32) -> Option<Self> {
        unsafe {
            if !prefs::animated() || w as u64 * h as u64 > 16_000_000 {
                return None;
            }
            let shell = GetShellWindow();
            if shell.is_null() {
                return None;
            }
            let icons = FindWindowExW(shell, null_mut(), wide("SHELLDLL_DefView").as_ptr(), null());
            if icons.is_null() || GetWindowLongW(icons, GWL_EXSTYLE) as u32 & WS_EX_LAYERED == 0 {
                return None;
            }

            let pixels = if let Some(old) = old {
                let img = image::load_from_memory_with_format(old, ImageFormat::Png).ok()?;
                let mut rgba = img
                    .resize_exact(w, h, image::imageops::FilterType::Triangle)
                    .into_rgba8();
                for p in rgba.pixels_mut() {
                    p.0.swap(0, 2);
                }
                rgba.into_raw()
            } else {
                [0xe3, 0xed, 0xf3, 0xff].repeat(w as usize * h as usize)
            };
            let mut pos = POINT { x: 0, y: 0 };
            if ScreenToClient(shell, &mut pos) == 0 {
                return None;
            }
            let name = wide("BirdyGoWallpaperTransition");
            let mut class: WNDCLASSW = std::mem::zeroed();
            class.lpfnWndProc = Some(paint);
            class.hInstance = GetModuleHandleW(null());
            class.lpszClassName = name.as_ptr();
            RegisterClassW(&class);
            let layer = CreateWindowExW(
                WS_EX_LAYERED | WS_EX_TRANSPARENT | WS_EX_NOACTIVATE,
                name.as_ptr(),
                null(),
                WS_CHILD,
                pos.x,
                pos.y,
                w as i32,
                h as i32,
                shell,
                null_mut(),
                GetModuleHandleW(null()),
                null(),
            );
            if layer.is_null() {
                return None;
            }
            let dc = CreateCompatibleDC(null_mut());
            let bitmap = CreateBitmap(w as i32, h as i32, 1, 32, pixels.as_ptr() as _);
            let original = SelectObject(dc, bitmap);
            let fade = Self {
                layer,
                dc,
                bitmap,
                original,
            };
            SetWindowLongPtrW(layer, GWLP_USERDATA, dc as isize);
            if original.is_null()
                || !fade.draw(0)
                || SetWindowPos(
                    layer,
                    icons,
                    pos.x,
                    pos.y,
                    w as i32,
                    h as i32,
                    SWP_NOACTIVATE | SWP_SHOWWINDOW,
                ) == 0
            {
                return None;
            }
            InvalidateRect(layer, null(), 0);
            if UpdateWindow(layer) == 0
                || IsWindowVisible(layer) == 0
                || (old.is_some() && !fade.draw(255))
            {
                return None;
            }
            Some(fade)
        }
    }

    fn draw(&self, alpha: u8) -> bool {
        unsafe { SetLayeredWindowAttributes(self.layer, 0, alpha, LWA_ALPHA) != 0 }
    }

    pub fn finish(self) {
        animate(Some(self), None, false);
    }
}

fn animate(desktop: Option<Fade>, mut preview: Option<preview::Thumbnail>, paper: bool) -> bool {
    let duration = prefs::DURATION.load(Ordering::Relaxed) as f32 / 1000.;
    let shoulder = if preview.is_some() { 0.48 } else { 0. };
    let start = Instant::now();
    #[cfg(test)]
    let mut steps = 0;
    loop {
        let elapsed = start.elapsed().as_secs_f32();
        let t = ((elapsed - shoulder) / duration).clamp(0., 1.);
        let remaining = duration + 2. * shoulder - elapsed;
        let alpha = if paper { paper_alpha(t) } else { opacity(t) };
        if let Some(thumb) = preview.as_mut() {
            let visibility = canvas::ease(elapsed.min(remaining) / 0.48);
            if !thumb.show(alpha, visibility) {
                preview = None;
            }
        }
        if desktop.is_none() && preview.is_none() {
            return false;
        }
        if let Some(layer) = &desktop {
            if !layer.draw(alpha) && preview.is_none() {
                return false;
            }
            #[cfg(test)]
            {
                let mut actual = 0;
                assert_ne!(
                    unsafe {
                        GetLayeredWindowAttributes(layer.layer, null_mut(), &mut actual, null_mut())
                    },
                    0
                );
                assert_eq!(actual, alpha);
                steps += 1;
            }
        }
        if remaining <= 0. {
            #[cfg(test)]
            eprintln!("Desktop opacity updates: {steps} in {:?}", start.elapsed());
            return true;
        }
        unsafe {
            let mut msg = std::mem::zeroed();
            while PeekMessageW(&mut msg, null_mut(), 0, 0, PM_REMOVE) != 0 {
                DispatchMessageW(&msg);
            }
            let before = Instant::now();
            if windows_sys::Win32::Graphics::Dwm::DwmFlush() < 0
                || before.elapsed() < Duration::from_millis(1)
            {
                thread::sleep(Duration::from_millis(8));
            }
        }
    }
}
// Hold the blank page briefly so an identical image visibly disappears.
fn paper_alpha(t: f32) -> u8 {
    opacity(((2. * t - 1.).abs() / 0.85).min(1.))
}
#[path = "preview.rs"]
mod preview;
fn opacity(t: f32) -> u8 {
    (255.0 * (1.0 - t * t * (3.0 - 2.0 * t))).round() as u8
}

pub fn demo(owner: HWND, png: Option<&[u8]>) -> bool {
    if !prefs::animated() {
        return false;
    }
    let (w, h) = unsafe {
        (
            GetSystemMetrics(SM_CXSCREEN) as u32,
            GetSystemMetrics(SM_CYSCREEN) as u32,
        )
    };
    let thumbnail = png.and_then(|data| preview::Thumbnail::new(owner, data));
    animate(Fade::layer(None, w, h), thumbnail, true)
}
#[test]
fn smooth_transition() {
    assert_eq!(
        (paper_alpha(0.), paper_alpha(0.5), paper_alpha(1.)),
        (0, 255, 0)
    );
    assert_eq!((opacity(0.), opacity(0.5), opacity(1.)), (255, 128, 0));
    for n in 1..=100 {
        assert!(opacity(n as f32 / 100.) <= opacity((n - 1) as f32 / 100.))
    }
}

impl Drop for Fade {
    fn drop(&mut self) {
        unsafe {
            DestroyWindow(self.layer);
            SelectObject(self.dc, self.original);
            DeleteObject(self.bitmap);
            DeleteDC(self.dc);
        }
    }
}

#[test]
#[ignore = "requires an interactive desktop with layered icons and animations enabled"]
fn desktop_transition() {
    unsafe {
        SetProcessDpiAwarenessContext(DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2);
    }
    let bytes = fs::read(std::env::var_os("ATLAS_TEST_PNG").unwrap()).unwrap();
    let (w, h) = unsafe {
        (
            GetSystemMetrics(SM_CXSCREEN) as u32,
            GetSystemMetrics(SM_CYSCREEN) as u32,
        )
    };
    let fade = Fade::start(&bytes, w, h).expect("desktop layer");
    assert!(fade.draw(192));
    fade.finish();
}

#[test]
#[ignore = "runs the fade preview on an interactive Windows desktop"]
fn simulate() {
    unsafe {
        SetProcessDpiAwarenessContext(DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2);
    }
    assert!(demo(null_mut(), None));
}
