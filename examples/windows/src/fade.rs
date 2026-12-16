//! A temporary child behind Explorer's icons. Never use an overlay above apps.
use super::*;
use std::time::{Duration, Instant};
use windows_sys::Win32::Graphics::Gdi::*;

pub struct Fade {
    layer: HWND,
    dc: HDC,
    bitmap: HBITMAP,
    original: HGDIOBJ,
    size: SIZE,
}

impl Fade {
    pub fn start(old: &[u8], w: u32, h: u32) -> Option<Self> {
        Self::layer(Some(old), w, h)
    }
    fn layer(old: Option<&[u8]>, w: u32, h: u32) -> Option<Self> {
        unsafe {
            let mut enabled = 0i32;
            SystemParametersInfoW(
                SPI_GETCLIENTAREAANIMATION,
                0,
                &mut enabled as *mut _ as _,
                0,
            );
            if enabled == 0 || w as u64 * h as u64 > 16_000_000 {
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
            let layer = CreateWindowExW(
                WS_EX_LAYERED | WS_EX_TRANSPARENT | WS_EX_NOACTIVATE,
                wide("STATIC").as_ptr(),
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
                size: SIZE {
                    cx: w as i32,
                    cy: h as i32,
                },
            };
            if original.is_null()
                || !fade.draw(if old.is_some() { 255 } else { 0 })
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
            Some(fade)
        }
    }

    fn draw(&self, alpha: u8) -> bool {
        let blend = BLENDFUNCTION {
            BlendOp: AC_SRC_OVER as u8,
            BlendFlags: 0,
            SourceConstantAlpha: alpha,
            AlphaFormat: 0,
        };
        unsafe {
            UpdateLayeredWindow(
                self.layer,
                null_mut(),
                null(),
                &self.size,
                self.dc,
                &POINT { x: 0, y: 0 },
                0,
                &blend,
                ULW_ALPHA,
            ) != 0
        }
    }

    fn animate(&self, reverse: bool) -> bool {
        let start = Instant::now();
        loop {
            let t = (start.elapsed().as_secs_f32() / 0.8).min(1.0);
            let alpha = opacity(t);
            if !self.draw(if reverse { 255 - alpha } else { alpha }) {
                return false;
            }
            if t >= 1.0 {
                return true;
            }
            thread::sleep(Duration::from_millis(16));
        }
    }
    pub fn finish(self) {
        self.animate(false);
    }
}
fn opacity(t: f32) -> u8 {
    (255.0 * (1.0 - t * t * (3.0 - 2.0 * t))).round() as u8
}

pub fn demo() -> bool {
    let (w, h) = unsafe {
        (
            GetSystemMetrics(SM_CXSCREEN) as u32,
            GetSystemMetrics(SM_CYSCREEN) as u32,
        )
    };
    let Some(layer) = Fade::layer(None, w, h) else {
        return false;
    };
    if !layer.animate(true) {
        return false;
    }
    thread::sleep(Duration::from_millis(350));
    layer.animate(false)
}
#[test]
fn smooth_transition() {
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
    assert!(demo());
}
