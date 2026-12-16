// Shared by the build script and the native renderer.
pub const SIZES: &[usize] = &[20, 25, 30, 35, 40, 45, 50, 60, 70, 80];
pub const FRAMES: usize = 12;
pub const NAMES: &[&str] = &[
    "layers-2",
    "sliders-horizontal",
    "power",
    "chevron-right",
    "chevron-left",
    "clock",
    "check",
    "cloud-off",
    "circle-alert",
    "refresh-cw",
];
pub const COLUMNS: usize = NAMES.len() + FRAMES;
// Allow the rotating arrow tips to extend beyond the SVG view box.
pub fn tile_size(size: usize) -> usize {
    size + 2 * (1 + size / 16)
}
