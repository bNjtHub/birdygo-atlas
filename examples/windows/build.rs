fn main() {
    // Rasterized from birdygo-atlas/sources/birdygo-original.svg at 16 to 256 px.
    println!("cargo:rerun-if-changed=birdygo.ico");
    winresource::WindowsResource::new()
        .set_manifest(include_str!("app.manifest"))
        .set_icon("birdygo.ico")
        .set("ProductName", "BirdyGo Atlas")
        .set("FileDescription", "BirdyGo Atlas")
        .compile()
        .expect("Windows icon and version resources");
}
