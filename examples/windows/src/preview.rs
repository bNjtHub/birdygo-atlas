//! A local copy of the collage stays visible even when apps cover the desktop.
use super::*;

pub(super) struct Thumbnail {
    surface: Fade,
    owner: HWND,
    origin: POINT,
    size: SIZE,
    pixels: Vec<u32>,
    bits: *mut u32,
    last: Option<u8>,
}

const PAPER: u32 = 0xf3ede3;
fn pixel(source: u32, amount: u8) -> u32 {
    let a = source >> 24;
    let channel = |shift: u32| {
        let old = (source >> shift) & 255;
        let new = (PAPER >> shift) & 255;
        let value = old * (255 - amount as u32) + new * amount as u32;
        (value * a + 32512) / 65025
    };
    (a << 24) | (channel(16) << 16) | (channel(8) << 8) | channel(0)
}

impl Thumbnail {
    pub(super) fn new(owner: HWND, data: &[u8]) -> Option<Self> {
        unsafe {
            let bounds = canvas::area();
            let dpi = GetDpiForSystem() as i32;
            let px = |n: i32| (n * dpi + 48) / 96;
            let mut anchor = RECT {
                left: bounds.right - px(368),
                top: bounds.bottom - px(96),
                right: bounds.right - px(16),
                bottom: bounds.bottom,
            };
            if !owner.is_null()
                && (IsWindowVisible(owner) == 0 || GetWindowRect(owner, &mut anchor) == 0)
            {
                return None;
            }
            let width = (anchor.right - anchor.left).min(bounds.right - bounds.left - px(32));
            let height = (anchor.top - bounds.top - px(32)).min(px(236));
            if width < 64 || height < 48 {
                return None;
            }
            let image = image::load_from_memory_with_format(data, ImageFormat::Png)
                .ok()?
                .thumbnail(width as u32, height as u32)
                .into_rgb8();
            let (w, h) = (image.width() as i32, image.height() as i32);
            let origin = POINT {
                x: anchor.right - (width + w) / 2,
                y: anchor.top - h - px(10),
            };
            let radius = px(16).min(h / 2).min(w / 2) as f32;
            let pixels = image
                .enumerate_pixels()
                .map(|(x, y, p)| {
                    let x = x as i32;
                    let y = y as i32;
                    let dx = (radius - 0.5 - x.min(w - 1 - x) as f32).max(0.);
                    let dy = (radius - 0.5 - y.min(h - 1 - y) as f32).max(0.);
                    let a = ((radius + 0.5 - dx.hypot(dy)).clamp(0., 1.) * 255.).round() as u8;
                    u32::from_be_bytes([a, p[0], p[1], p[2]])
                })
                .collect();
            let layer = CreateWindowExW(
                WS_EX_LAYERED
                    | WS_EX_TRANSPARENT
                    | WS_EX_NOACTIVATE
                    | WS_EX_TOOLWINDOW
                    | WS_EX_TOPMOST,
                wide("STATIC").as_ptr(),
                null(),
                WS_POPUP,
                origin.x,
                origin.y,
                w,
                h,
                null_mut(),
                null_mut(),
                GetModuleHandleW(null()),
                null(),
            );
            if layer.is_null() {
                return None;
            }
            let dc = CreateCompatibleDC(null_mut());
            let mut info: BITMAPINFO = std::mem::zeroed();
            info.bmiHeader.biSize = std::mem::size_of::<BITMAPINFOHEADER>() as u32;
            info.bmiHeader.biWidth = w;
            info.bmiHeader.biHeight = -h;
            info.bmiHeader.biPlanes = 1;
            info.bmiHeader.biBitCount = 32;
            let mut bits = null_mut();
            let bitmap = CreateDIBSection(dc, &info, DIB_RGB_COLORS, &mut bits, null_mut(), 0);
            let original = SelectObject(dc, bitmap);
            let surface = Fade {
                layer,
                dc,
                bitmap,
                original,
            };
            if original.is_null() || bits.is_null() {
                return None;
            }
            Some(Self {
                surface,
                owner,
                origin,
                size: SIZE { cx: w, cy: h },
                pixels,
                bits: bits.cast(),
                last: None,
            })
        }
    }

    pub(super) fn show(&mut self, amount: u8, visibility: f32) -> bool {
        unsafe {
            if !self.owner.is_null() && IsWindowVisible(self.owner) == 0 {
                return false;
            }
            let first = self.last.is_none();
            if self.last != Some(amount) {
                GdiFlush();
                let dst = std::slice::from_raw_parts_mut(self.bits, self.pixels.len());
                for (p, &src) in dst.iter_mut().zip(&self.pixels) {
                    *p = pixel(src, amount);
                }
                self.last = Some(amount);
            }
            let blend = BLENDFUNCTION {
                BlendOp: AC_SRC_OVER as _,
                BlendFlags: 0,
                SourceConstantAlpha: (visibility * 255.).round() as u8,
                AlphaFormat: AC_SRC_ALPHA as _,
            };
            let ok = UpdateLayeredWindow(
                self.surface.layer,
                null_mut(),
                &self.origin,
                &self.size,
                self.surface.dc,
                &POINT { x: 0, y: 0 },
                0,
                &blend,
                ULW_ALPHA,
            );
            if first && ok != 0 {
                ShowWindow(self.surface.layer, SW_SHOWNOACTIVATE);
            }
            ok != 0 && IsWindowVisible(self.surface.layer) != 0
        }
    }
}

#[test]
fn unchanged_image_reaches_paper_and_returns() {
    for src in [0xff254436, 0xff783422, 0xff101010] {
        assert_eq!(pixel(src, paper_alpha(0.)), src);
        assert_eq!(pixel(src, paper_alpha(0.5)), 0xff000000 | PAPER);
        assert_eq!(pixel(src, paper_alpha(1.)), src);
    }
    assert_eq!(pixel(0, 255), 0);
}
#[test]
#[ignore = "runs a thumbnail preview on the interactive Windows desktop"]
fn preview_without_desktop_layer() {
    unsafe {
        SetProcessDpiAwarenessContext(DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2);
    }
    let bytes = fs::read(std::env::var_os("ATLAS_TEST_PNG").unwrap()).unwrap();
    let mut thumb = Thumbnail::new(null_mut(), &bytes).unwrap();
    let i = thumb
        .pixels
        .iter()
        .position(|&p| p >> 24 == 255 && p & 255 < 100)
        .unwrap();
    for a in [0, 255, 0] {
        assert!(thumb.show(a, 0.));
        unsafe {
            assert_eq!(
                *thumb.bits.add(i),
                if a == 0 {
                    thumb.pixels[i]
                } else {
                    0xff000000 | PAPER
                }
            );
        }
    }
    assert!(animate(None, Some(thumb), true));
}
