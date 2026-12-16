//! Print the `.lapkernel` built-ins as JSON, for scripts/lapkernel-reference.py.
use laplace_sampler_syntax::symbols::{self, Builtin, BuiltinKind};
use serde_json::{json, Value};

fn entry(b: &Builtin) -> Value {
    json!({
        "name": b.name,
        "kind": match b.kind {
            BuiltinKind::Value => "value",
            BuiltinKind::Function => "function",
            BuiltinKind::Terminal => "terminal",
        },
        "signatures": b.signatures,
        "doc": b.doc,
        "rng": b.rng,
        "needs_chain": b.needs_chain,
    })
}

fn main() {
    let out = json!({
        "builtins": symbols::builtins().iter().map(entry).collect::<Vec<_>>(),
        "population": symbols::population_builtins().iter().map(entry).collect::<Vec<_>>(),
        "batches": symbols::batch_builtins().iter().map(entry).collect::<Vec<_>>(),
    });
    println!("{}", serde_json::to_string_pretty(&out).unwrap());
}
