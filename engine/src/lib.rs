//! Derechito's engine. No dependencies, no network, no storage: pixels in, pixels out.
//! The browser writes RGBA into `alloc`ed memory, calls `detect` or `flatten`, and reads the results back.
pub mod detect; pub mod geo; pub mod image;
use geo::Quad; use image::{Image, Mode}; use std::cell::RefCell;
#[derive(Default)]
struct Out { nums: [f64; 12], image: Vec<u8> }
thread_local!(static OUT: RefCell<Out> = RefCell::default());

#[no_mangle] pub extern "C" fn alloc(n: usize) -> *mut u8 { let mut v = Vec::<u8>::with_capacity(n); let p = v.as_mut_ptr(); std::mem::forget(v); p }
/// # Safety
/// `p` must come from `alloc(n)` and not be used again.
#[no_mangle] pub unsafe extern "C" fn release(p: *mut u8, n: usize) { drop(Vec::from_raw_parts(p, 0, n)); }
/// Eight corner coordinates, then: sure, width, height, mode
#[no_mangle] pub extern "C" fn numbers() -> *mut f64 { OUT.with(|o| o.borrow_mut().nums.as_mut_ptr()) }
#[no_mangle] pub extern "C" fn pixels() -> *const u8 { OUT.with(|o| o.borrow().image.as_ptr()) }
/// Frees the last picture, so phones get the memory back
#[no_mangle] pub extern "C" fn clear() { OUT.with(|o| o.borrow_mut().image = Vec::new()); }
/// # Safety
/// `p` must hold `w * h * 4` initialised bytes.
#[no_mangle] pub unsafe extern "C" fn detect(p: *const u8, w: usize, h: usize, quick: u32) { let f = detect::detect(std::slice::from_raw_parts(p, w * h * 4), w, h, quick != 0); OUT.with(|o| { let n = &mut o.borrow_mut().nums; for i in 0..4 { n[i * 2] = f.quad[i][0]; n[i * 2 + 1] = f.quad[i][1]; } n[8] = f.sure as u8 as f64; }); }
/// Follows the corners in `numbers` into this frame; "sure" is 0 when the sheet is lost.
/// # Safety
/// `p` must hold `w * h * 4` initialised bytes.
#[no_mangle] pub unsafe extern "C" fn track(p: *const u8, w: usize, h: usize) { OUT.with(|o| { let n = &mut o.borrow_mut().nums; let q: Quad = [[n[0], n[1]], [n[2], n[3]], [n[4], n[5]], [n[6], n[7]]]; let r = detect::track(std::slice::from_raw_parts(p, w * h * 4), w, h, &q); n[8] = r.is_some() as u8 as f64; if let Some(q) = r { for i in 0..4 { n[i * 2] = q[i][0]; n[i * 2 + 1] = q[i][1]; } } }); }
/// Uses the corners in `numbers`. Mode: 0 decides by itself, 1 clean, 2 black and white, 3 photo.
/// # Safety
/// `p` must hold `w * h * 4` initialised bytes.
#[no_mangle] pub unsafe extern "C" fn flatten(p: *const u8, w: usize, h: usize, mode: u32, max: f64) {
    let n = OUT.with(|o| { let mut o = o.borrow_mut(); o.image = Vec::new(); o.nums }); let q: Quad = [[n[0], n[1]], [n[2], n[3]], [n[4], n[5]], [n[6], n[7]]]; let mut im: Image = image::warp(std::slice::from_raw_parts(p, w * h * 4), w, h, &q, max);
    let mode = match mode { 1 => Mode::Clean, 2 => Mode::Ink, 3 => Mode::Photo, _ => if image::is_paper(&im) { Mode::Clean } else { Mode::Photo } }; image::clean(&mut im, mode);
    OUT.with(|o| { let mut o = o.borrow_mut(); o.nums[9] = im.w as f64; o.nums[10] = im.h as f64; o.nums[11] = match mode { Mode::Clean => 1.0, Mode::Ink => 2.0, Mode::Photo => 3.0 }; o.image = im.data; });
}
