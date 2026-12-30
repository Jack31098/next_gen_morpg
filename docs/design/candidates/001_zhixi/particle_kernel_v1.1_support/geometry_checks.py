#!/usr/bin/env python3
"""织隙 v1.1：有限代数与静态检查，不是几何场或颗粒动力学模拟器。

运行：python particle_kernel_v1.1_support/geometry_checks.py
依赖：Python 3、NumPy、SciPy、SymPy。
结果写入脚本同目录 geometry_checks.json。出现失败时返回非零退出码。
"""
from __future__ import annotations

import json
import platform
from pathlib import Path
from typing import Any

import numpy as np
import scipy
from scipy.integrate import quad
import sympy as sp


RESULTS: list[dict[str, Any]] = []


def record(code: str, title: str, passed: bool, details: dict[str, Any], scope: str) -> None:
    RESULTS.append({"id": code, "title": title, "passed": bool(passed),
                    "details": details, "evidence_scope": scope})


def main() -> int:
    z, a, ell, tg = sp.symbols("z a ell tg", positive=True, real=True)
    f = sp.sqrt(z*z + a*a)
    kr = -sp.diff(f, z, 2)/f
    kt = (1-sp.diff(f,z)**2)/f**2
    k2 = sp.simplify(4*(2*kr**2+kt**2))
    expected_k2 = 12*a**4/(z*z+a*a)**4
    record("G01", "球对称测试喉道曲率不变量", sp.simplify(k2-expected_k2)==0,
           {"K_squared": str(k2)}, "指定三维空间度量的符号恒等式，不是场方程解。")

    e = tg*(8*sp.sqrt(3)*sp.pi**2*a + 18*sp.pi**2*ell**2/a)
    n_a, n_l, n_t = 1.3, .7, 2.1
    def integrand(x: float) -> float:
        curv = np.sqrt(12.)*n_a*n_a/(x*x+n_a*n_a)**2
        return n_t*4*np.pi*(x*x+n_a*n_a)*(curv+n_l*n_l*curv*curv)
    measured, err = quad(integrand, -np.inf, np.inf, epsabs=1e-10, epsrel=1e-11)
    analytic = float(e.subs({a:n_a, ell:n_l, tg:n_t}))
    record("G02", "测试喉道弯曲能积分", abs(measured-analytic)<1e-8,
           {"numeric": measured, "analytic": analytic, "absolute_error": abs(measured-analytic),
            "quadrature_error_estimate": err}, "无限端测试形状的一次积分核对；不含有限世界连接区。")

    astar = sp.Pow(3,sp.Rational(3,4))*ell/2
    emin = 24*sp.Pow(3,sp.Rational(1,4))*sp.pi**2*tg*ell
    first = sp.simplify(sp.diff(e,a).subs(a,astar))
    second = sp.simplify(sp.diff(e,a,2).subs(a,astar))
    record("G03", "一参数最低半径与最低能", first==0 and second.is_positive is True and sp.simplify(e.subs(a,astar)-emin)==0,
           {"a_star":str(astar),"E_min":str(emin),"second_derivative":str(second)},
           "只允许半径 a 变化的子族最低点；不代表完整变分驻点。")

    F,P,Q=sp.symbols("F P Q", real=True)
    lag=2*sp.sqrt(2*F**2*Q**2+(1-P**2)**2)+4*ell**2*(2*Q**2+(1-P**2)**2/F**2)
    subs={F:f,P:sp.diff(f,z),Q:sp.diff(f,z,2)}
    residual=sp.diff(lag,F).subs(subs)-sp.diff(sp.diff(lag,P).subs(subs),z)+sp.diff(sp.diff(lag,Q).subs(subs),z,2)
    r0=sp.simplify(residual.subs(z,0))
    expected=4*sp.sqrt(3)/a-40*ell**2/a**3
    atmin=sp.simplify(r0.subs(a,astar))
    record("G04", "完整径向形变的喉部变分残差", sp.simplify(r0-expected)==0 and atmin!=0 and sp.simplify(atmin+124*sp.sqrt(3)/(9*astar))==0,
           {"residual_at_throat":str(r0),"at_restricted_minimum":str(atmin),
            "equivalent_at_minimum":"-124*sqrt(3)/(9*a_star)"},
           "明确反例：该 Ellis 型空间形状在 a_star 处不是仅靠 E_bend 支撑的无源驻点。")

    x,y,z2=sp.symbols("x y z", real=True)
    sx=sp.Function("s")(x)
    coords=(x,y,z2); h=sp.diag(sx*sx,1,1); hi=h.inv()
    gamma=[[[sp.simplify(sum(hi[i,l]*(sp.diff(h[l,k],coords[j])+sp.diff(h[l,j],coords[k])-sp.diff(h[j,k],coords[l])) for l in range(3))/2)
             for k in range(3)] for j in range(3)] for i in range(3)]
    nonzero=[]
    for i in range(3):
        for j in range(3):
            for k in range(3):
                for l in range(3):
                    rr=sp.simplify(sp.diff(gamma[i][j][l],coords[k])-sp.diff(gamma[i][j][k],coords[l])+
                         sum(gamma[i][m][k]*gamma[m][j][l]-gamma[i][m][l]*gamma[m][j][k] for m in range(3)))
                    if rr!=0: nonzero.append([i,j,k,l,str(rr)])
    record("G05", "平板压缩构型的空间曲率为零", len(nonzero)==0,
           {"metric":"diag(s(x)^2,1,1)","nonzero_riemann_components":nonzero},
           "s>0 的指定测试区域；不等于所有局域球形压缩泡均零能。")

    rho, area, u, c, delta=sp.symbols("rho area u c delta",positive=True,real=True)
    profile=6*u**5-15*u**4+10*u**3
    qvalue=sp.integrate(sp.diff(profile,u)**2,(u,0,1))
    mg=8*rho*area*qvalue/delta*(1-c**(-sp.Rational(1,2)))**2
    sval, sdot=sp.symbols("s sdot", positive=True, real=True)
    hh=sp.diag(sval*sval,1,1)
    hdot=sp.diag(2*sval*sdot,0,0)
    contracted=sp.simplify(rho*area/8*sp.sqrt(hh.det())*sp.trace(hh.inv()*hdot*hh.inv()*hdot))
    kinetic_residual=sp.simplify(contracted-rho*area/2*sdot**2/sval)
    record("G06", "示例几何动能的移动壁惯量", qvalue==sp.Rational(10,7) and kinetic_residual==0,
           {"profile":"6*u^5-15*u^4+10*u^3","Q":str(qvalue),"M_g":str(mg),
            "large_C_limit":str(sp.limit(mg,c,sp.oo)),"metric_contraction_residual":str(kinetic_residual)},
           "条件采用 T_g^test 并强制保持轮廓；不是自由传播解。")

    tt=sp.symbols("t",real=True); ss=sp.Function("s")(tt)
    mom,m=sp.symbols("pi m",positive=True,real=True)
    vv=mom/(m*ss**2); kinetic=mom**2/(2*m*ss**2)
    work=-sp.Rational(1,2)*m*sp.diff(ss**2,tt)*vv**2
    record("G07", "均匀压缩时粒子动能与几何功率", sp.simplify(sp.diff(kinetic,tt)-work)==0,
           {"K":"pi^2/(2*m*s(t)^2)","identity_residual":str(sp.simplify(sp.diff(kinetic,tt)-work))},
           "无自旋、无其他势、给定均匀时变度量；共轭动量保持，压缩增加动能。")

    yy=sp.Function("y")(tt)
    T_s=rho*area/2*sp.diff(ss,tt)**2/ss
    T_y=sp.simplify(T_s.subs(ss,yy**2).doit())
    r_y=sp.simplify(sp.diff(sp.diff(T_y,sp.diff(yy,tt)),tt)-sp.diff(T_y,yy))
    record("G08", "平板平直子模型缺少自行平移恢复机制", sp.simplify(r_y-4*rho*area*sp.diff(yy,tt,2))==0,
           {"kinetic_reduced":str(T_y),"Euler_Lagrange_residual":str(r_y)},
           "沿此平直子族自由真空方程是 y_tt=0；非平凡紧支撑移动轮廓一般不是解。")

    length=sp.symbols("Lw",positive=True,real=True)
    ecyl=sp.simplify(tg*(2/a**2+ell**2*4/a**4)*4*sp.pi*a*a*length)
    target=8*sp.pi*tg*length+16*sp.pi*tg*ell**2*length/a**2
    record("G09", "圆柱喉道段静态能", sp.simplify(ecyl-target)==0,
           {"E_cylinder":str(ecyl)}, "仅圆柱段，不含两端接头；不决定 Lw 与外部洞口距离的关系。")

    mass1,mass2=2.,3.; mu=mass1*mass2/(mass1+mass2)
    angle=.43
    rotation=np.array([[np.cos(angle),-np.sin(angle),0.],[np.sin(angle),np.cos(angle),0.],[0.,0.,1.]])
    n=np.array([1.,0.,0.]); nj=rotation@n
    vi=np.array([.1,.3,-.2]); vj=rotation@np.array([2.1,-.1,.5])
    w=float(n@(rotation.T@vj-vi)); du=.37
    wp=np.copysign(np.sqrt(w*w-2*du/mu),w); imp=mu*(wp-w)
    vip=vi-imp*n/mass1; vjp=vj+imp*nj/mass2
    dk=.5*mass1*(vip@vip-vi@vi)+.5*mass2*(vjp@vjp-vj@vj)
    transported=mass1*(vip-vi)+rotation.T@(mass2*(vjp-vj))
    imp_back=mu*(w-wp)
    restored=np.linalg.norm(vip-imp_back*n/mass1-vi)+np.linalg.norm(vjp+imp_back*nj/mass2-vj)
    record("G10", "固定几何端点输运的反应冲量", abs(dk+du)<1e-12 and np.linalg.norm(transported)<1e-12 and restored<1e-12,
           {"delta_K_plus_delta_U":float(dk+du),"transported_pair_momentum_residual":float(np.linalg.norm(transported)),"reverse_error":float(restored)},
           "给定等距输运与固定几何的局部能量检查；不证明动态几何事件的全局 Noether 荷闭合。")

    j0,j1,p0,p1=sp.symbols("J0 J1 P0 P1",real=True)
    active_balance=sp.simplify((p0+p1)+(j0-p0)+(j1-p1)-(j0+j1))
    record("G11", "主动功率和源储能抵消", active_balance==0,
           {"identity_residual":str(active_balance)},
           "目标切空间内用 h(F,v) 计功的代数恒等式；不包含未定义的主动几何执行器。")

    G,M,r,offset,lg=sp.symbols("G M r offset lG",positive=True,real=True)
    potential=-G*M*(1/(r+offset)-2/lg+(r+offset)/lg**2)
    acceleration=-sp.diff(potential,r)
    expected_g=-G*M*(1/(r+offset)**2-1/lg**2)
    tide=sp.diff(acceleration,r)
    record("G12", "跨喉道径向引力与潮汐标度", sp.simplify(acceleration-expected_g)==0 and sp.simplify(tide-2*G*M/(r+offset)**3)==0,
           {"radial_acceleration":str(acceleration),"radial_derivative":str(tide)},
           "唯一有效径向路径 d=r+offset<lG 的集中源近似，不是完整地球场。")

    aa,bb,mu0,k=sp.symbols("A B4 mu k",positive=True,real=True)
    b2=sp.symbols("B2",nonnegative=True,real=True)
    omega=sp.sqrt((mu0+b2*k*k+bb*k**4)/aa)
    ratio=sp.simplify(sp.limit(sp.diff(omega,k)/k,k,sp.oo))
    record("G13", "条件二次模态的高波数群速度", sp.simplify(ratio-2*sp.sqrt(bb/aa))==0,
           {"limit_vgroup_over_k":str(ratio)},
           "另设二次动力学后的结论；不是未光滑化 K 范数的已得色散关系，也不是信号前沿定理。")

    # 同一源对只有一个距离值，多条路线本身不复制颗粒。
    def pair_u(distance: float) -> float:
        cutoff=10.
        return -(1/distance-2/cutoff+distance/cutoff**2) if distance<cutoff else 0.
    single=pair_u(2.)
    duplicate=pair_u(min(2.,2.))
    routesum=pair_u(2.)+pair_u(2.)
    record("G14", "距离核的路径重复不变性", single==duplicate and routesum!=single,
           {"single_pair_energy":single,"same_pair_duplicate_route_energy":duplicate,"incorrect_route_sum":routesum},
           "演示所选计数约定；等长路径的方向分支仍未由该测试解决。")

    data={"document":"particle_kernel_v1.1.md","check_suite_version":"1.1",
          "release_date":"2026-12-30","environment":{"python":platform.python_version(),"numpy":np.__version__,"scipy":scipy.__version__,"sympy":sp.__version__},
          "summary":{"checks":len(RESULTS),"passed":sum(r["passed"] for r in RESULTS),"failed":sum(not r["passed"] for r in RESULTS)},
          "limitations":["未执行颗粒世界或几何场时间演化。","未证明虫洞稳定、拓扑成核、曲速巡航或高能门槛。","v1.0 支持脚本未随本次上传，未声称重跑其历史结果。"],
          "results":RESULTS}
    path=Path(__file__).resolve().with_name("geometry_checks.json")
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(data["summary"],ensure_ascii=False))
    print(path)
    return 0 if all(r["passed"] for r in RESULTS) else 1


if __name__=="__main__":
    raise SystemExit(main())
