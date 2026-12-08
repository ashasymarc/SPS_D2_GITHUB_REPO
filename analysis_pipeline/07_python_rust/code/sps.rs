//! Dependency-free SPS reference algorithms. f64, forward DFT uses negative phase.
use std::f64::consts::PI;

fn same_len(x: &[f64], z: &[f64]) -> Result<(), &'static str> {
    if x.len() != z.len() { return Err("length mismatch"); }
    if x.iter().chain(z).any(|v| !v.is_finite()) { return Err("non-finite input"); }
    Ok(())
}
pub fn add(x: &[f64], z: &[f64]) -> Result<Vec<f64>, &'static str> { same_len(x,z)?; Ok(x.iter().zip(z).map(|(a,b)|a+b).collect()) }
pub fn subtract(x: &[f64], z: &[f64]) -> Result<Vec<f64>, &'static str> { same_len(x,z)?; Ok(x.iter().zip(z).map(|(a,b)|a-b).collect()) }
pub fn multiply(x: &[f64], z: &[f64]) -> Result<Vec<f64>, &'static str> { same_len(x,z)?; Ok(x.iter().zip(z).map(|(a,b)|a*b).collect()) }
pub fn convolve_full(x: &[f64], h: &[f64]) -> Result<Vec<f64>, &'static str> {
    if x.iter().chain(h).any(|v| !v.is_finite()) { return Err("non-finite input"); }
    if x.is_empty() || h.is_empty() { return Ok(vec![]); }
    let mut y=vec![0.0; x.len()+h.len()-1];
    for n in 0..y.len() { for k in 0..h.len() { if n>=k && n-k<x.len() { y[n]+=x[n-k]*h[k]; } } }
    Ok(y)
}
pub fn fir_causal(x: &[f64], b: &[f64]) -> Result<Vec<f64>, &'static str> {
    if x.iter().chain(b).any(|v| !v.is_finite()) { return Err("non-finite input"); }
    let mut y=vec![0.0; x.len()];
    for n in 0..x.len() { for k in 0..b.len().min(n+1) { y[n]+=b[k]*x[n-k]; } }
    Ok(y)
}
/// Complex vector represented as (real, imaginary) pairs.
pub fn dft(x: &[f64]) -> Result<Vec<(f64,f64)>, &'static str> {
    if x.iter().any(|v| !v.is_finite()) { return Err("non-finite input"); }
    let n=x.len(); let mut out=vec![(0.0,0.0);n];
    if n==0 { return Ok(out); }
    for k in 0..n { for j in 0..n {
        let a=-2.0*PI*(k as f64)*(j as f64)/(n as f64);
        out[k].0 += x[j]*a.cos(); out[k].1 += x[j]*a.sin();
    }} Ok(out)
}
pub fn idft(x: &[(f64,f64)]) -> Result<Vec<(f64,f64)>, &'static str> {
    if x.iter().any(|(a,b)| !a.is_finite() || !b.is_finite()) { return Err("non-finite input"); }
    let n=x.len(); let mut out=vec![(0.0,0.0);n]; if n==0{return Ok(out)}
    for j in 0..n { for k in 0..n {
        let a=2.0*PI*(k as f64)*(j as f64)/(n as f64);
        out[j].0 += x[k].0*a.cos()-x[k].1*a.sin();
        out[j].1 += x[k].0*a.sin()+x[k].1*a.cos();
    } out[j].0/=n as f64; out[j].1/=n as f64; } Ok(out)
}

#[cfg(test)] mod tests {
 use super::*;
 fn close(a:&[f64],b:&[f64]) { assert_eq!(a.len(),b.len()); for (x,y) in a.iter().zip(b) { assert!((x-y).abs()<1e-10,"{x} != {y}"); } }
 #[test] fn add_values(){close(&add(&[1.,2.,3.],&[3.,1.,-1.]).unwrap(),&[4.,3.,2.]);}
 #[test] fn subtract_values(){close(&subtract(&[1.,2.,3.],&[3.,1.,-1.]).unwrap(),&[-2.,1.,4.]);}
 #[test] fn multiply_values(){close(&multiply(&[1.,2.,3.],&[3.,1.,-1.]).unwrap(),&[3.,2.,-3.]);}
 #[test] fn reject_length(){assert!(add(&[1.],&[1.,2.]).is_err());}
 #[test] fn reject_nan(){assert!(add(&[f64::NAN],&[1.]).is_err());}
 #[test] fn convolution_manual(){close(&convolve_full(&[1.,2.,3.],&[1.,-1.,2.]).unwrap(),&[1.,1.,3.,1.,6.]);}
 #[test] fn impulse_identity(){close(&convolve_full(&[2.,-1.,4.],&[1.]).unwrap(),&[2.,-1.,4.]);}
 #[test] fn convolution_commutative(){close(&convolve_full(&[1.,2.],&[3.,4.,5.]).unwrap(),&convolve_full(&[3.,4.,5.],&[1.,2.]).unwrap());}
 #[test]
fn test_fir_causal() {
    close(
        &super::fir_causal(&[1., 2., 3.], &[0.5, 0.5]).unwrap(),
        &[0.5, 1.5, 2.5]
    );
}
 #[test] fn dft_idft_roundtrip(){let x=[1.,0.,-1.,0.]; let y=idft(&dft(&x).unwrap()).unwrap(); close(&y.iter().map(|v|v.0).collect::<Vec<_>>(),&x); close(&y.iter().map(|v|v.1).collect::<Vec<_>>(),&[0.;4]);}
 #[test] fn parseval(){let x=[1.,2.,3.];let xenergy:f64=x.iter().map(|v|v*v).sum();let X=dft(&x).unwrap();let fenergy:f64=X.iter().map(|(a,b)|a*a+b*b).sum::<f64>()/x.len() as f64;assert!((xenergy-fenergy).abs()<1e-10);}
 #[test] fn empty_convolution(){assert!(convolve_full(&[],&[1.,2.]).unwrap().is_empty());}
}

fn main() {
    let x=[1.0,2.0,3.]; let z=[3.0,1.0,-1.]; let h=[1.0,-1.0,2.];
    let fmt=|v:Vec<f64>| v.iter().map(|x|format!("{:.15}",x)).collect::<Vec<_>>().join(",");
    println!("ADD={}",fmt(add(&x,&z).unwrap()));
    println!("SUB={}",fmt(subtract(&x,&z).unwrap()));
    println!("MUL={}",fmt(multiply(&x,&z).unwrap()));
    println!("CONV={}",fmt(convolve_full(&x,&h).unwrap()));
    println!("FIR={}",fmt(fir_causal(&x,&[0.5,0.5]).unwrap()));
    let X=dft(&[1.0,0.0,-1.0,0.0]).unwrap();
    println!("DFT_REAL={}",fmt(X.iter().map(|v|v.0).collect()));
    println!("DFT_IMAG={}",fmt(X.iter().map(|v|v.1).collect()));
}
