#[path = "src/glyphs.rs"]
mod glyphs;
use glyphs::*;
use resvg::{tiny_skia, usvg};

fn render_icons() {
    println!("cargo:rerun-if-changed=src/glyphs.rs");
    let width = tile_size(*SIZES.last().unwrap()) * COLUMNS;
    let height: usize = SIZES.iter().copied().map(tile_size).sum();
    let mut alpha = vec![0u8; width * height];
    for col in 0..COLUMNS {
        let name = NAMES[col.min(NAMES.len() - 1)];
        let path = format!("icons/{name}.svg");
        println!("cargo:rerun-if-changed={path}");
        let svg = std::fs::read_to_string(path)
            .unwrap()
            .replace("currentColor", "#fff");
        let tree = usvg::Tree::from_data(svg.as_bytes(), &usvg::Options::default()).unwrap();
        // Last columns are the gentle clockwise turn on hover.
        let angle = 0.36 * col.saturating_sub(NAMES.len() - 1) as f32 / FRAMES as f32;
        let mut top = 0;
        for &size in SIZES {
            let n = tile_size(size);
            let mut tile = tiny_skia::Pixmap::new(n as _, n as _).unwrap();
            let scale = size as f32 / tree.size().width();
            let mid = n as f32 / 2.;
            let transform = tiny_skia::Transform::from_scale(scale, scale)
                .post_translate((n - size) as f32 / 2., (n - size) as f32 / 2.)
                .post_rotate_at(angle.to_degrees(), mid, mid);
            resvg::render(&tree, transform, &mut tile.as_mut());
            for (i, pixel) in tile.pixels().iter().enumerate() {
                alpha[(top + i / n) * width + col * n + i % n] = pixel.alpha();
            }
            top += n;
        }
    }
    let file = std::path::PathBuf::from(std::env::var_os("OUT_DIR").unwrap()).join("icons.png");
    let encoder = png::Encoder::new(
        std::fs::File::create(file).unwrap(),
        width as _,
        height as _,
    );
    encoder
        .write_header()
        .unwrap()
        .write_image_data(&alpha)
        .unwrap();
}

fn main() {
    render_icons();
    println!("cargo:rerun-if-changed=source.rc");
    // Rasterized from birdygo-atlas/sources/birdygo-original.svg at 16 to 256 px.
    println!("cargo:rerun-if-changed=birdygo.ico");
    winresource::WindowsResource::new()
        .set_manifest(include_str!("app.manifest"))
        .set_icon("birdygo.ico")
        .append_rc_content(include_str!("source.rc"))
        .set("ProductName", "BirdyGo Atlas")
        .set("FileDescription", "BirdyGo Atlas")
        .compile()
        .expect("Windows icon and version resources");
}
