//! Double-buffered, supersampled drawing in logical pixels.
use super::*;
use std::time::Instant;
use windows_sys::Win32::Graphics::Gdi::*;

pub const BG: u32 = 0x192a3c;
pub const WHITE: u32 = 0xf5f7f6;
pub const SOFT: u32 = 0xbcccd8;
pub const TEAL: u32 = 0x7de0d6;
pub const AMBER: u32 = 0xffb773;
pub const TICK: usize = 11;
pub fn now() -> u64 {
    static START: std::sync::OnceLock<Instant> = std::sync::OnceLock::new();
    START.get_or_init(Instant::now).elapsed().as_millis() as u64
}
pub fn ease(t: f32) -> f32 {
    let x = t.clamp(0., 1.);
    x * x * (3. - 2. * x)
}
pub fn blend(a: u32, b: u32, t: f32) -> u32 {
    let mut c = 0;
    for n in [0, 8, 16] {
        let x = ((a >> n) & 255) as f32;
        let y = ((b >> n) & 255) as f32;
        c |= ((x + (y - x) * t).round() as u32) << n;
    }
    c
}
fn rgb(c: u32) -> u32 {
    c.swap_bytes() >> 8
}
pub unsafe fn area() -> RECT {
    let mut a = RECT {
        left: 0,
        top: 0,
        right: GetSystemMetrics(SM_CXSCREEN),
        bottom: GetSystemMetrics(SM_CYSCREEN),
    };
    SystemParametersInfoW(SPI_GETWORKAREA, 0, &mut a as *mut _ as _, 0);
    a
}
pub unsafe fn position(hwnd: HWND, x: i32, y: i32, w: i32, h: i32, r: i32, alpha: f32) {
    let region = CreateRoundRectRgn(0, 0, w + 1, h + 1, r * 2, r * 2);
    if !region.is_null() && SetWindowRgn(hwnd, region, 0) == 0 {
        DeleteObject(region);
    }
    SetLayeredWindowAttributes(hwnd, 0, (alpha * 250.).round() as u8, LWA_ALPHA);
    SetWindowPos(
        hwnd,
        HWND_TOPMOST,
        x,
        y,
        w,
        h,
        SWP_NOACTIVATE | SWP_SHOWWINDOW,
    );
    InvalidateRect(hwnd, null(), 0);
}
#[path = "glyphs.rs"]
mod glyphs;
use glyphs::*;

#[derive(Clone, Copy)]
pub enum Glyph {
    Layers,
    Sliders,
    Power,
    Right,
    Left,
    Clock,
    Check(f32),
    Offline,
    Alert,
    Refresh(f32),
}
impl Glyph {
    fn column(self) -> usize {
        match self {
            Self::Layers => 0,
            Self::Sliders => 1,
            Self::Power => 2,
            Self::Right => 3,
            Self::Left => 4,
            Self::Clock => 5,
            Self::Check(_) => 6,
            Self::Offline => 7,
            Self::Alert => 8,
            Self::Refresh(t) => {
                NAMES.len() - 1 + (t.clamp(0., 1.) * FRAMES as f32).round() as usize
            }
        }
    }
}
fn masks() -> &'static image::GrayImage {
    static MASKS: std::sync::OnceLock<image::GrayImage> = std::sync::OnceLock::new();
    MASKS.get_or_init(|| {
        image::load_from_memory(include_bytes!(concat!(env!("OUT_DIR"), "/icons.png")))
            .unwrap()
            .into_luma8()
    })
}

// Pixel coverage of a rounded corner, measured at the pixel centre.
fn coverage(dx: f32, dy: f32, r: f32) -> f32 {
    (r + 0.5 - (dx * dx + dy * dy).sqrt()).clamp(0., 1.)
}

#[path = "typography.rs"]
mod typography;

pub struct Canvas {
    labels: std::cell::RefCell<Vec<typography::Label>>,
    bits: *mut u32,
    stride: usize,
    height: usize,
    icons: std::cell::RefCell<Vec<(Glyph, i32, i32, u32)>>,
    dc: HDC,
}
impl Canvas {
    pub unsafe fn paint(hwnd: HWND, w: i32, h: i32, draw: impl FnOnce(&Self)) {
        let mut ps = std::mem::zeroed();
        let dst = BeginPaint(hwnd, &mut ps);
        let mut r = std::mem::zeroed();
        GetClientRect(hwnd, &mut r);
        if !dst.is_null() && r.right > 0 && r.bottom > 0 {
            Self::compose(dst, w, h, r.right, r.bottom, draw, |frame| {
                BitBlt(dst, 0, 0, r.right, r.bottom, frame, 0, 0, SRCCOPY);
            });
        }
        EndPaint(hwnd, &ps);
    }

    // Only publish complete frames. In particular, never flush a glyph-free
    // background to the window while composing the SVG masks.
    pub(super) unsafe fn compose(
        dst: HDC,
        w: i32,
        h: i32,
        width: i32,
        height: i32,
        draw: impl FnOnce(&Self),
        present: impl FnOnce(HDC),
    ) {
        let dc = CreateCompatibleDC(dst);
        if dc.is_null() {
            return;
        }
        let mut info: BITMAPINFO = std::mem::zeroed();
        info.bmiHeader.biSize = std::mem::size_of::<BITMAPINFOHEADER>() as u32;
        info.bmiHeader.biWidth = w * 2;
        info.bmiHeader.biHeight = -h * 2;
        info.bmiHeader.biPlanes = 1;
        info.bmiHeader.biBitCount = 32;
        let mut bits = null_mut();
        let bmp = CreateDIBSection(dc, &info, DIB_RGB_COLORS, &mut bits, null_mut(), 0);
        let prev = SelectObject(dc, bmp);
        if !prev.is_null() && !bits.is_null() {
            let c = Self {
                bits: bits.cast(),
                stride: (w * 2) as usize,
                height: (h * 2) as usize,
                dc,
                labels: Default::default(),
                icons: Default::default(),
            };
            for n in 0..h {
                c.rect(0, n, w, 1, blend(0x213649, 0x111e2f, n as f32 / h as f32));
            }
            draw(&c);
            if width == w * 2 && height == h * 2 {
                // At 200% the existing DIB is already at native resolution.
                if c.finish_frame(dc, width, height, 2.) {
                    present(dc);
                }
            } else {
                let frame = CreateCompatibleDC(dst);
                if !frame.is_null() {
                    let native = CreateCompatibleBitmap(dst, width, height);
                    let old = SelectObject(frame, native);
                    if !old.is_null() {
                        SetStretchBltMode(frame, HALFTONE);
                        SetBrushOrgEx(frame, 0, 0, null_mut());
                        if StretchBlt(frame, 0, 0, width, height, dc, 0, 0, w * 2, h * 2, SRCCOPY)
                            != 0
                            && c.finish_frame(frame, width, height, width as f32 / w as f32)
                        {
                            present(frame);
                        }
                        SelectObject(frame, old);
                    }
                    DeleteObject(native);
                    DeleteDC(frame);
                }
            }
            SelectObject(dc, prev);
        }
        DeleteObject(bmp);
        DeleteDC(dc);
    }
    pub fn rect(&self, x: i32, y: i32, w: i32, h: i32, color: u32) {
        if w < 1 || h < 1 {
            return;
        }
        unsafe {
            let brush = GetStockObject(DC_BRUSH);
            SetDCBrushColor(self.dc, rgb(color));
            FillRect(
                self.dc,
                &RECT {
                    left: x * 2,
                    top: y * 2,
                    right: (x + w) * 2,
                    bottom: (y + h) * 2,
                },
                brush,
            );
        }
    }
    pub fn round(&self, x: i32, y: i32, w: i32, h: i32, r: i32, color: u32) {
        self.smooth_rect(x as f32, y, w, h, r, color);
    }

    pub fn smooth_rect(&self, x: f32, y: i32, w: i32, h: i32, r: i32, color: u32) {
        let left = x * 2.;
        let right = left + (w * 2) as f32;
        let radius = (r * 2).min(w).min(h) as f32;
        // Flush queued GDI writes before accessing the same top-down DIB.
        let pixels = unsafe {
            GdiFlush();
            std::slice::from_raw_parts_mut(self.bits, self.stride * self.height)
        };
        let x0 = (left.floor() as usize).min(self.stride);
        let x1 = (right.ceil() as usize).min(self.stride);
        let mid0 = ((left + radius).ceil() as usize).min(x1);
        let mid1 = ((right - radius).floor() as usize).clamp(mid0, x1);
        for j in 0..2 * h {
            let row = (y * 2 + j) as usize;
            if row >= self.height {
                continue;
            }
            let line = &mut pixels[row * self.stride..(row + 1) * self.stride];
            let dy = (radius - j.min(2 * h - 1 - j) as f32 - 0.5).max(0.);
            line[mid0..mid1].fill(color);
            for i in (x0..mid0).chain(mid1..x1) {
                let px = i as f32 + 0.5;
                let dx = (radius - (px - left).min(right - px)).max(0.);
                let a = coverage(dx, dy, radius);
                if a > 0. {
                    line[i] = if a >= 1. {
                        color
                    } else {
                        blend(line[i], color, a)
                    };
                }
            }
        }
    }
    fn label(&self, text: &str, label: typography::Label) {
        self.labels.borrow_mut().push(typography::Label {
            text: text.encode_utf16().collect(),
            ..label
        });
    }
    pub fn text(&self, x: i32, y: i32, size: i32, bold: bool, color: u32, text: &str) {
        let style = typography::Label {
            x,
            y,
            size,
            bold,
            color,
            ..Default::default()
        };
        self.label(text, style);
    }
    pub fn heading(&self, x: i32, y: i32, size: i32, color: u32, text: &str) {
        let style = typography::Label {
            x,
            y,
            size,
            color,
            serif: true,
            ..Default::default()
        };
        self.label(text, style);
    }
    pub fn centered(&self, y: i32, width: i32, size: i32, color: u32, text: &str) {
        let style = typography::Label {
            y,
            size,
            bold: true,
            color,
            width,
            ..Default::default()
        };
        self.label(text, style);
    }

    unsafe fn finish_frame(&self, dc: HDC, width: i32, height: i32, scale: f32) -> bool {
        // Rasterize glyphs only after the background reaches the physical pixel grid.
        typography::draw(dc, width, height, scale, &self.labels.borrow())
            && self.draw_icons(dc, scale)
    }
    pub fn icon(&self, glyph: Glyph, x: i32, y: i32, color: u32) {
        self.icons.borrow_mut().push((glyph, x, y, color));
    }
    // Composite after the background blit so each mask pixel maps to one screen pixel.
    unsafe fn draw_icons(&self, dst: HDC, scale: f32) -> bool {
        if self.icons.borrow().is_empty() {
            return true;
        }
        let target = (20. * scale).round() as usize;
        let &size = SIZES.iter().min_by_key(|s| s.abs_diff(target)).unwrap();
        let top: usize = SIZES
            .iter()
            .take_while(|&&s| s < size)
            .copied()
            .map(tile_size)
            .sum();
        let n = tile_size(size);
        let src = CreateCompatibleDC(dst);
        if src.is_null() {
            return false;
        }
        let mut info: BITMAPINFO = std::mem::zeroed();
        info.bmiHeader.biSize = std::mem::size_of::<BITMAPINFOHEADER>() as u32;
        info.bmiHeader.biWidth = n as i32;
        info.bmiHeader.biHeight = -(n as i32);
        info.bmiHeader.biPlanes = 1;
        info.bmiHeader.biBitCount = 32;
        let mut bits = null_mut();
        let bmp = CreateDIBSection(src, &info, DIB_RGB_COLORS, &mut bits, null_mut(), 0);
        let old = SelectObject(src, bmp);
        let mut complete = !old.is_null() && !bits.is_null();
        if complete {
            let sheet = masks();
            for &(glyph, x, y, color) in self.icons.borrow().iter() {
                debug_assert!(glyph.column() < COLUMNS);
                let left = glyph.column() * n;
                let visible = match glyph {
                    Glyph::Check(t) => (t * n as f32).round() as i32,
                    _ => n as i32,
                };
                if visible <= 0 {
                    continue;
                }
                GdiFlush();
                let pixels = std::slice::from_raw_parts_mut(bits.cast::<u32>(), n * n);
                for (i, p) in pixels.iter_mut().enumerate() {
                    let a = sheet.as_raw()[(top + i / n) * sheet.width() as usize + left + i % n]
                        as u32;
                    let channel = |shift: u32| (((color >> shift) & 255) * a + 127) / 255;
                    *p = (a << 24) | (channel(16) << 16) | (channel(8) << 8) | channel(0);
                }
                let origin = |v: i32| (v as f32 * scale).round() as i32 - n as i32 / 2;
                if GdiAlphaBlend(
                    dst,
                    origin(x),
                    origin(y),
                    visible,
                    n as _,
                    src,
                    0,
                    0,
                    visible,
                    n as _,
                    BLENDFUNCTION {
                        BlendOp: AC_SRC_OVER as _,
                        BlendFlags: 0,
                        SourceConstantAlpha: 255,
                        AlphaFormat: AC_SRC_ALPHA as _,
                    },
                ) == 0
                {
                    complete = false;
                    break;
                }
            }
            SelectObject(src, old);
        }
        DeleteObject(bmp);
        DeleteDC(src);
        complete
    }

    pub fn thumbnail(&self, image: &image::RgbaImage) {
        let (w, h) = (image.width() as i32, image.height() as i32);
        unsafe {
            let mut info: BITMAPINFO = std::mem::zeroed();
            info.bmiHeader.biSize = std::mem::size_of::<BITMAPINFOHEADER>() as u32;
            info.bmiHeader.biWidth = w;
            info.bmiHeader.biHeight = -h;
            info.bmiHeader.biPlanes = 1;
            info.bmiHeader.biBitCount = 32;
            SetDIBitsToDevice(
                self.dc,
                354 - w / 2,
                284 - h / 2,
                w as u32,
                h as u32,
                0,
                0,
                0,
                h as u32,
                image.as_ptr() as _,
                &info,
                DIB_RGB_COLORS,
            );
        }
    }

    pub fn logo(&self, x: i32, y: i32, n: i32) {
        unsafe {
            let icon = LoadImageW(
                GetModuleHandleW(null()),
                1usize as _,
                IMAGE_ICON,
                n * 2,
                n * 2,
                LR_SHARED,
            );
            DrawIconEx(
                self.dc,
                x * 2,
                y * 2,
                icon,
                n * 2,
                n * 2,
                0,
                null_mut(),
                DI_NORMAL,
            );
        }
    }
}
#[test]
fn svg_masks_have_solid_strokes_and_transparent_edges() {
    let sheet = masks();
    let mut top = 0;
    for &size in SIZES {
        let n = tile_size(size);
        for col in 0..COLUMNS {
            let mut max = 0;
            for y in 0..n {
                for x in 0..n {
                    let a = sheet.as_raw()[(top + y) * sheet.width() as usize + col * n + x];
                    if x == 0 || y == 0 || x + 1 == n || y + 1 == n {
                        assert_eq!(a, 0, "column {col}, size {n}");
                    }
                    max = max.max(a);
                }
            }
            assert!(max > 220, "column {col}, size {n}");
        }
        top += n;
    }
}
#[test]
fn round_edges_use_partial_coverage() {
    assert_eq!(coverage(0., 0., 14.), 1.);
    assert_eq!(coverage(14., 14., 14.), 0.);
    assert_eq!(coverage(14., 0., 14.), 0.5);
    assert!((1..14).any(|x| {
        let a = coverage(x as f32, 10., 14.);
        a > 0. && a < 1.
    }));
}
