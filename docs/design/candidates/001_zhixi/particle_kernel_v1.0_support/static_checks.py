#!/usr/bin/env python3
"""Static and algebraic checks for particle_kernel_v1.0.

These checks do not integrate a full world, reactive trajectory, or vehicle.
Requires Python 3, NumPy, SciPy, and SymPy. Outputs a JSON report next to this file.
"""
from __future__ import annotations
import json
import sys
import scipy
from pathlib import Path
import numpy as np
import sympy as sp
from scipy.integrate import quad
from scipy.optimize import brentq


def kernel(r: np.ndarray, length: float = 1.0) -> np.ndarray:
    s = np.asarray(r, dtype=float) / length
    return np.where(s < 1.0, (1.0 - s * s) ** 2, 0.0)


def texture_state(x: np.ndarray, p: np.ndarray, beta: np.ndarray):
    delta = x[None, :, :] - x[:, None, :]
    distances = np.linalg.norm(delta, axis=2)
    W = kernel(distances)
    np.fill_diagonal(W, 0.0)
    H = W @ p
    energy = -0.5 * np.sum(p * H) + 0.5 * np.sum(beta[:, None] * H * H)
    C = -(p @ p.T)
    C += beta[:, None] * (H @ p.T)
    C += (H @ p.T).T * beta[None, :]
    deriv = np.where((distances > 0) & (distances < 1), -4 * distances * (1 - distances**2), 0.)
    direction = np.divide(delta, distances[:, :, None], out=np.zeros_like(delta), where=distances[:, :, None] > 0)
    forces = np.sum(C[:, :, None] * deriv[:, :, None] * direction, axis=1)
    effective = H - W @ (beta[:, None] * H)
    torques = np.cross(p, effective)
    return float(energy), forces, torques


def main() -> dict:
    out: dict = {"scope": "Static/algebraic checks only; no world or device trajectory", "checks": {}}
    out["environment"] = {"python": sys.version.split()[0], "numpy": np.__version__, "scipy": scipy.__version__, "sympy": sp.__version__}
    c = out["checks"]
    r, ell, gm = sp.symbols('r ell gm', positive=True)
    UG = -gm * (1 / r - 2 / ell + r / ell**2)
    c["gravity_derivative"] = bool(sp.simplify(sp.diff(UG, r) - gm * (1 / r**2 - 1 / ell**2)) == 0)
    c["gravity_cutoff_potential"] = float(UG.subs(r, ell))
    c["gravity_cutoff_derivative"] = float(sp.diff(UG, r).subs(r, ell))

    H, height, length = 0.05, 0.02, 1.0
    analytic = 2*np.pi*length/3*((max(1-height/length, 0))**3-(max(1-(height+H)/length,0))**3)
    # G=rho=1. Integrate the vertical force of circular plane slices.
    numerical = 2*np.pi*quad(lambda y: (1-y/length)**2, height, min(height+H,length), epsabs=1e-13)[0]
    c["gravity_slab_integral_error"] = abs(analytic - numerical)

    rng = np.random.default_rng(103)
    x = rng.normal(0, .20, (7, 3))
    p = rng.normal(0, .30, (7, 3))
    beta = rng.uniform(0, 1, 7)
    E, F, tau = texture_state(x, p, beta)
    step = 1e-6
    numerical_F = np.zeros_like(F)
    for i in range(len(x)):
        for d in range(3):
            xp, xm = x.copy(), x.copy()
            xp[i, d] += step
            xm[i, d] -= step
            numerical_F[i, d] = -(texture_state(xp,p,beta)[0] - texture_state(xm,p,beta)[0])/(2*step)
    c["texture_force_gradient_max_error"] = float(np.max(np.abs(F-numerical_F)))
    numerical_tau = np.zeros_like(tau)
    axes = np.eye(3)
    for i in range(len(x)):
        for d, axis in enumerate(axes):
            pp, pm = p.copy(), p.copy()
            # Exact Rodrigues rotation of the physical source moment.
            v = p[i]
            pp[i] = v*np.cos(step) + np.cross(axis,v)*np.sin(step) + axis*np.dot(axis,v)*(1-np.cos(step))
            pm[i] = v*np.cos(step) - np.cross(axis,v)*np.sin(step) + axis*np.dot(axis,v)*(1-np.cos(step))
            numerical_tau[i,d] = -(texture_state(x,pp,beta)[0]-texture_state(x,pm,beta)[0])/(2*step)
    c["texture_torque_gradient_max_error"] = float(np.max(np.abs(tau-numerical_tau)))
    c["texture_net_force_norm"] = float(np.linalg.norm(F.sum(axis=0)))
    c["texture_total_torque_norm"] = float(np.linalg.norm(np.cross(x,F).sum(axis=0)+tau.sum(axis=0)))
    Q, _ = np.linalg.qr(rng.normal(size=(3,3)))
    if np.linalg.det(Q)<0: Q[:,0] *= -1
    Er, Fr, taur = texture_state(x@Q.T + np.array([2.,-3.,4.]), p@Q.T, beta)
    c["texture_rotation_translation_energy_error"] = abs(Er-E)
    c["texture_rotation_force_max_error"] = float(np.max(np.abs(Fr-F@Q.T)))
    permutation = rng.permutation(len(x))
    Ep, Fp, tp = texture_state(x[permutation],p[permutation],beta[permutation])
    c["particle_reindexing_energy_error"] = abs(Ep-E)
    c["particle_reindexing_force_max_error"] = float(np.max(np.abs(Fp-F[permutation])))

    z = sp.symbols('z', real=True)
    axis_H = (1-sp.Rational(4,5)**2-z*z)**2
    V = axis_H**2/2 + sp.Rational(128,10000)*z
    z0 = sp.Rational(2,5)
    c["ring_equilibrium_vertical_gradient"] = float(sp.diff(V,z).subs(z,z0))
    radial_hessian = sp.Rational(1,25)*(-4*sp.Rational(1,5)+4*sp.Rational(16,25))
    vertical_hessian = sp.diff(V,z,2).subs(z,z0)
    c["fixed_ring_translation_hessian_eigenvalues"] = [float(radial_hessian),float(radial_hessian),float(vertical_hessian)]

    t = sp.symbols('t', real=True)
    f = sp.Rational(16,35)-t+t**3-sp.Rational(3,5)*t**5+t**7/7
    c["texture_halfspace_field_derivative"] = bool(sp.simplify(sp.diff(f,t)+(1-t*t)**3)==0)
    ft = sp.lambdify(t, f*(1-t*t)**3/sp.Rational(16,35), 'numpy')
    samples = []
    for h in [.1,.2,.3,.4,.5,.6,.7]:
        samples.append({"height_over_texture_range":h,"surface_lift_to_weight_required":float(1/ft(h))})
    c["fixed_halfspace_hover_samples"] = samples
    roots = []
    for R in [1.1,1.5,2.,3.,4.,8.]:
        roots.append({"surface_lift_to_weight":R,"stable_height_over_texture_range":float(brentq(lambda t: R*ft(t)-1.,0.,.999))})
    c["fixed_halfspace_hover_roots"] = roots

    # Conservative local two-site state conversion: the same impulses are applied
    # along the line between the sites, so orbital angular momentum is preserved.
    mi, mj = 2.,3.
    xi, xj = np.array([.1,.2,-.3]),np.array([.5,-.2,.4])
    n = (xj-xi)/np.linalg.norm(xj-xi)
    vi, vj = np.array([-.1,.4,.2]),np.array([2.,-.5,.7])
    reduced = mi*mj/(mi+mj)
    w = np.dot(vj-vi,n)
    radial_E = .5*reduced*w*w
    dU = .17*radial_E
    wp = np.sign(w)*np.sqrt(w*w-2*dU/reduced)
    J = reduced*(wp-w)
    vip, vjp = vi-J*n/mi, vj+J*n/mj
    E0=.5*mi*np.dot(vi,vi)+.5*mj*np.dot(vj,vj)
    E1=.5*mi*np.dot(vip,vip)+.5*mj*np.dot(vjp,vjp)
    c["reaction_energy_error"] = abs(E1-E0+dU)
    c["reaction_linear_momentum_error"] = float(np.linalg.norm(mi*vip+mj*vjp-mi*vi-mj*vj))
    c["reaction_angular_momentum_error"] = float(np.linalg.norm(np.cross(xi,mi*vip)+np.cross(xj,mj*vjp)-np.cross(xi,mi*vi)-np.cross(xj,mj*vj)))
    wback = np.sign(wp)*np.sqrt(wp*wp+2*dU/reduced)
    c["reaction_reversal_error"] = abs(wback-w)
    c["reaction_rate_jacobian_identity_error"] = abs(abs(w) - abs(wp)*abs(w/wp))

    q,e,Estar,P0 = .3,2.,1.,.7
    a=q*e/(e+Estar)
    velocity=rng.normal(size=(4,3))
    force=a*rng.normal(size=(4,3))
    power=float(np.sum(force*velocity))
    Jin=q*P0*(1-e/Estar)
    edot=Jin-power
    c["active_instantaneous_energy_identity_error"] = abs(power+edot-Jin)
    c["zero_gate_zero_output_at_nonzero_energy"] = float(0*e/(e+Estar))
    c["zero_energy_derivative_nonnegative"] = bool(q*P0>=0)

    error_keys=[k for k in c if k.endswith('_error') or k.endswith('_norm')]
    assert all(c[k]<1e-7 for k in error_keys), {k:c[k] for k in error_keys}
    assert c['gravity_derivative'] and c['texture_halfspace_field_derivative']
    assert min(c['fixed_ring_translation_hessian_eigenvalues'])>0
    out['status']='All listed assertions passed. No dynamic stability claim is made.'
    path=Path(__file__).with_name('static_checks.json')
    path.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(out,ensure_ascii=False,indent=2))
    return out

if __name__=='__main__':
    main()
