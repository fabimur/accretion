use std::fmt;

/// A ring of gas in the accretion disk.
#[derive(Debug, Clone)]
struct Ring {
    radius: f64,
    label: &'static str,
}

impl Ring {
    const INNER_EDGE: f64 = 6.0;

    /// Relative temperature of a thin disk: hottest just outside the edge.
    fn temperature(&self) -> f64 {
        let x = Self::INNER_EDGE / self.radius;
        (x.powi(3) * (1.0 - x.sqrt())).max(0.0).powf(0.25)
    }
}

impl fmt::Display for Ring {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        let bar = "█".repeat((self.temperature() * 60.0) as usize);
        write!(f, "{:<6} {bar}", self.label)
    }
}

fn main() {
    let rings = [(8.0, "core"), (16.0, "peach"), (40.0, "ember"), (90.0, "dust")];
    for (radius, label) in rings {
        println!("{}", Ring { radius, label });
    }
}
