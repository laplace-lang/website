#!/usr/bin/env python3
"""Write src/content/docs/reference/lapis.mdx.

Usage: python3 scripts/lapis-reference.py

The prose is scripts/lapis-reference.template.mdx. The built-in names and
library functions come from the compiler's own table (the one the checker
uses), printed by scripts/lapis-symbols, which builds against the compiler
checkout next to this one (../laplace). Run it with the checkout of the release
the site documents.

Every built-in name that is not a library function needs a line in CONTEXT,
POPULATION or BATCHES below, and the library functions are sorted into GROUPS:
a name the script does not know fails it, so none is left out.
"""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "scripts/lapis-reference.template.mdx"
OUT = ROOT / "src/content/docs/reference/lapis.mdx"
DUMPER = ROOT / "scripts/lapis-symbols"
COMPILER = ROOT.parent / "laplace"

# One line each, for the names that are not library functions.
CONTEXT = {
    "q": "The current position, on the unconstrained scale. Under `block(...)`, only the block's coordinates.",
    "lp": "The log density at `q`, up to a constant, with the Jacobian.",
    "grad": "The gradient of `lp` at `q`. Costs a gradient evaluation if the kernel reads it at all.",
    "dim": "The number of coordinates in `q`. Allowed in tuning defaults.",
    "metric": "The scale that warmup has learned for each coordinate, as a variance; a `matrix[dim, dim]` when the `@adapt(metric)` value is a matrix. See [What `metric` is](#what-metric-is).",
    "is_warmup": "*Experimental.* 1 during warmup, 0 after it.",
    "iteration": "*Experimental.* How many times this kernel has run `step`, counting the current one; 0 in `init`.",
    "append": "*Experimental.* Adds `x` at the end of the growing array `a`.",
    "log_density": "The log density at `x`, as `lp` is at `q`. `-inf` outside the support. Cached, so proposing `x` afterwards costs nothing.",
    "log_density_grad": "The log density and the gradient at `x`.",
    "log_density_hessian": "*Experimental.* The log density, the gradient and the matrix of second derivatives at `x`.",
    "hessian_vector": "*Experimental.* The log density at `x`, and the second derivatives at `x` times `v`, without the whole matrix.",
    "leapfrog": "`steps` leapfrog steps of Hamiltonian dynamics from `q` with momentum `p`. Returns the new position, momentum, log density and gradient.",
    "propose": "Ends the step: accepts `q_new` with probability `min(1, exp(lp(q_new) - lp + log_correction))`, else stays.",
    "move": "Ends the step: goes to `q_new`. Stops the run if the density there is not finite.",
    "stat": "*Experimental.* Reports a number about this step, for `@adapt(step_size, stat = ...)` and the output. Only in `step`.",
    "print": "Writes its arguments to the terminal, for finding mistakes. Dropped on the JAX backend.",
}
POPULATION = {
    "others": "The positions of the other half of the population, one column per chain.",
    "others_lp": "Their log densities, in the same order.",
    "n_others": "How many columns `others` has.",
    "shared_archive": "The population's store of earlier positions, one column per entry, oldest first.",
    "n_shared_archive": "How many columns `shared_archive` has.",
}
BATCHES = {
    "log_density_grad_batch": "The log density and gradient at `x`, estimated from this step's batch and scaled to the whole data.",
    "data_size": "How many observations the batched data has.",
    "batch_size": "How many observations each batch has.",
}

VECTORS = """dot_product sum rep_vector rep_matrix max min mean dot_self norm2 norm1 squared_distance
distance softmax log_softmax rows cols col row set_col set_row to_vector to_matrix size num_elements
prod variance sd zeros_vector ones_vector linspaced_vector one_hot_vector head tail segment
append_row append_col reverse sort_asc sort_desc cumulative_sum log_sum_exp select""".split()
MATRICES = """identity_matrix diag_matrix diagonal trace determinant log_determinant inverse
cholesky_decompose eigenvalues_sym eigenvectors_sym eigendecompose_sym crossprod tcrossprod
multiply_lower_tri_self_transpose quad_form mdivide_left mdivide_left_tri_low mdivide_left_spd
add_diag diag_pre_multiply diag_post_multiply quad_form_diag quad_form_sym trace_quad_form
mdivide_right mdivide_right_tri_low mdivide_right_spd log_determinant_spd inverse_spd chol2inv
rows_dot_product rows_dot_self symmetrize_from_lower_tri batch_multiply batch_crossprod
batch_transpose""".split()


def group_of(name):
    if name.endswith("_rng"):
        return "Random numbers"
    if re.search(r"_(lpdf|lpmf|lcdf|lccdf)$", name):
        return "Densities"
    if name.startswith("gp_"):
        return "Covariance functions"
    if name in VECTORS:
        return "Vectors"
    if name in MATRICES:
        return "Matrices"
    return "Numbers"


GROUPS = ["Numbers", "Vectors", "Matrices", "Covariance functions", "Random numbers", "Densities"]
GROUP_INTRO = {
    "Numbers": "Elementwise functions, constants and other functions of numbers.",
    "Vectors": "",
    "Matrices": "",
    "Covariance functions": "As Stan's `gp_*_cov`. The points are an `array[] real` or an `array[] vector`.",
    "Random numbers": "The last column says which draws each function takes from the chain's stream, "
                      "which fixes the order of the random numbers.",
    "Densities": "",
}


def dump():
    env = dict(os.environ)
    env.setdefault("CARGO_TARGET_DIR", str(COMPILER / "target"))
    out = subprocess.run(
        ["cargo", "run", "-q", "--release", "--manifest-path", str(DUMPER / "Cargo.toml")],
        check=True, capture_output=True, text=True, env=env,
    ).stdout
    return json.loads(out)


def text(s):
    """Markdown text for a table cell: MDX-safe outside code spans, no bare `|`."""
    parts = s.split("`")
    for i, p in enumerate(parts):
        if i % 2 == 0:
            p = p.replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")
        parts[i] = p.replace("|", "\\|")
    return "`".join(parts)


def code(s):
    return "`" + s.replace("|", "\\|") + "`"


def draws(s):
    s = re.sub(r" \(rand_distr::\w+\)", "", s)
    s = s.replace(" (rng.random::<f64>())", "")
    s = re.sub(r"rand_distr::(\w+)\(([^)]*)\)", r"a \1(\2) draw", s)
    s = re.sub(r"rand_distr::(\w+)", r"a \1 draw", s)
    if "rand_distr" in s or "rng." in s:
        sys.exit(f"draw description not cleaned: {s}")
    return s


def described(entries, lines, what):
    names = [e["name"] for e in entries]
    if set(names) != set(lines):
        sys.exit(f"{what}: undescribed {sorted(set(names) - set(lines))}, "
                 f"unknown {sorted(set(lines) - set(names))}")
    return "\n".join(
        f"| {'<br />'.join(code(s) for s in e['signatures'])} | {lines[e['name']]} |"
        for e in entries
    )


def main():
    data = dump()
    builtins = data["builtins"]
    context = [b for b in builtins if b["name"] in CONTEXT]
    library = [b for b in builtins if b["name"] not in CONTEXT]
    # Context entries come first in the checker's order; a new one would
    # land among the library functions without a line here.
    if builtins[: len(context)] != context:
        sys.exit("a new context built-in needs a line in CONTEXT")

    sections = []
    for group in GROUPS:
        rows = [b for b in library if group_of(b["name"]) == group]
        rows.sort(key=lambda b: b["name"])
        rng = group == "Random numbers"
        head = "| Function | Meaning |" + (" Draws |" if rng else "")
        rule = "| --- | --- |" + (" --- |" if rng else "")
        body = [head, rule]
        for b in rows:
            sig = "<br />".join(code(s) for s in b["signatures"])
            row = f"| {sig} | {text(b['doc'])} |"
            if rng:
                row += f" {text(draws(b['rng']))} |"
            elif b["rng"] != "none":
                sys.exit(f"{b['name']} draws random numbers but is not in Random numbers")
            body.append(row)
        intro = GROUP_INTRO[group]
        sections.append(f"### {group}\n\n" + (intro + "\n\n" if intro else "") + "\n".join(body))

    page = TEMPLATE.read_text()
    page = page.replace("{{CONTEXT}}", described(context, CONTEXT, "CONTEXT"))
    page = page.replace("{{POPULATION}}", described(data["population"], POPULATION, "POPULATION"))
    page = page.replace("{{BATCHES}}", described(data["batches"], BATCHES, "BATCHES"))
    page = page.replace("{{LIBRARY}}", "\n\n".join(sections))
    if "{{" in page:
        sys.exit("a placeholder was left in the template")
    OUT.write_text(page)
    print(f"wrote {OUT.relative_to(ROOT)} ({len(library)} library functions)")


if __name__ == "__main__":
    main()
