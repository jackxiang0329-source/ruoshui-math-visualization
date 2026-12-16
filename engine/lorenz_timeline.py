"""EP021 shared shot and frame sampling; no rendering or numerical-library dependencies."""
import math

DURATION = 45
SHOTS=[(0,3,19,23,2,'微小差异，巨大分离','两条轨迹 · 初值相差十万分之一'),(3,9,0,4,0,'确定的三条方程','同一规则 · 两组初值'),(9,15,4,10,1,'吸引子的双翼','经典参数 · RK4 数值轨迹'),(15,33,10,28,2,'微扰如何被放大','模型时间与画面时间不同'),(33,42,28,35,2,'确定性不等于可预测','距离曲线 · 非李雅普诺夫指数'),(42,45,35,35,2,'混沌中的秩序','有限时间数值示意')]


def frame_state(frame, fps, dt, samples):
    """Return (shot index, model time, trajectory index) for a global frame.

    Preserve the preview's binary64 arithmetic and nearest-grid rounding.
    A segment must pass the global frame number, never its local frame number.
    The intentional 3-second opening recap is a cut, not a continuous trajectory.
    """
    if type(fps) is not int or fps not in (30, 60):
        raise ValueError('unsupported frame rate')
    if type(frame) is not int or not 0 <= frame < DURATION * fps:
        raise ValueError('frame outside timeline')
    if not math.isfinite(dt) or dt <= 0 or type(samples) is not int or samples <= 0:
        raise ValueError('invalid trajectory grid')
    if abs((samples - 1) * dt - SHOTS[-1][3]) > 1e-10:
        raise ValueError('trajectory grid does not cover the model timeline exactly')
    t = frame / fps
    j = next(i for i, s in enumerate(SHOTS) if s[0] <= t < s[1])
    s = SHOTS[j]
    u = (t - s[0]) / (s[1] - s[0])
    model = s[2] + (s[3] - s[2]) * u
    return j, model, min(samples - 1, round(model / dt))
