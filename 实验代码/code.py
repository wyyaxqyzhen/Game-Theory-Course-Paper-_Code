
"""
mec_game_plots.py

基于前面四（+1）个 MATLAB 绘图脚本，使用 Python + NumPy + Matplotlib 复现：
    1. Fig1：运营商 A 收益 R_A 随 (p_o^A, p_r^A) 的 3D 曲面
    2. Fig2：固定价格下，运营商 A / B 收益随佣金 δ 变化
    3. Fig3：时延敏感度 γ 对四类资源池选择占比的影响
    4. Fig4-A：在 (p_o^A, p_r^A) 空间下的四区域划分 (R1–R4)
    5. Fig4-B：在 (p_o^B, p_r^B) 空间下的四区域划分 (R1–R4)
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib import cm
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401（为了启用 3D 投影）


# =============================================================================
# 一些通用的绘图风格设置
# =============================================================================

def setup_matplotlib_chinese():
    """

    """
    plt.rcParams['font.sans-serif'] = ['SimHei']  # 使用黑体显示中文
    plt.rcParams['axes.unicode_minus'] = False    # 正常显示负号
    plt.rcParams['figure.figsize'] = (7, 5)       # 默认画布大小


# =============================================================================
# Fig1：运营商 A 收益 R_A 随 (p_o^A, p_r^A) 的 3D 曲面
# =============================================================================

def compute_RA_surface():
    """
    根据我们设计的简化模型，构建一个双运营商场景下的
    运营商 A 收益曲面 R_A(p_o^A, p_r^A)。

    返回：
        PR, PO, RA_surf  (meshgrid X, Y, Z)
    """
    # 愿付值采样点
    N = 4001
    u = np.linspace(0.0, 1.0, N)

    # 模型参数（和 MATLAB 版保持一致）
    gamma = 0.30          # 时延敏感度
    delta = 0.30          # 抽成比例

    # 资源质量（越大越好）
    qAo = 0.70
    qAs_base = 0.50
    qBo = 0.65
    qBs = 0.55

    # 时延（越大越差）
    dAo = 0.30
    dAs = 0.50
    dBo = 0.40
    dBs = 0.60

    # A 的价格扫描
    poA_list = np.linspace(0.05, 0.80, 30)
    prA_list = np.linspace(0.05, 0.80, 30)

    # B 的价格固定
    poB = 0.35
    prB = 0.30

    RA_surf = np.zeros((poA_list.size, prA_list.size))

    for i, poA in enumerate(poA_list):
        for j, prA in enumerate(prA_list):

            # 转售池质量随价格提高
            qAs = qAs_base + 0.35 * (prA / np.max(prA_list))

            # 四类池效用：U = u*(q - gamma*d) - p
            U_Ao = u * (qAo - gamma * dAo) - poA
            U_As = u * (qAs - gamma * dAs) - prA
            U_Bo = u * (qBo - gamma * dBo) - poB
            U_Bs = u * (qBs - gamma * dBs) - prB

            # 还有“不买”的选项，效用为 0
            U_all = np.vstack([
                U_Ao,
                U_As,
                U_Bo,
                U_Bs,
                np.zeros_like(u)
            ])

            Umax = np.max(U_all, axis=0)
            idx = np.argmax(U_all, axis=0)

            choose_Ao = np.mean((idx == 0) & (Umax > 0))
            choose_As = np.mean((idx == 1) & (Umax > 0))

            RA = poA * choose_Ao + delta * prA * choose_As

            RA_surf[i, j] = RA

    PR, PO = np.meshgrid(prA_list, poA_list)
    return PR, PO, RA_surf


def plot_fig1_surface():
    """
    绘制运营商 A 收益三维曲面。
    """
    PR, PO, RA_surf = compute_RA_surface()

    fig = plt.figure()
    ax = fig.add_subplot(111, projection='3d')

    # 画 3D 曲面（去掉网格线）
    surf = ax.plot_surface(
        PR, PO, RA_surf,
        cmap=cm.turbo,
        edgecolor='none'
    )

    fig.colorbar(surf, shrink=0.5, aspect=10)

    ax.set_xlabel('p_r^A', fontsize=12, fontweight='bold')
    ax.set_ylabel('p_o^A', fontsize=12, fontweight='bold')
    ax.set_zlabel('R_A', fontsize=12, fontweight='bold')
    ax.set_title('Fig 1：运营商 A 收益随 (p_o^A, p_r^A) 变化',
                 fontsize=14, fontweight='bold')

    # 调整视角
    ax.view_init(elev=30, azim=135)

    # 坐标轴加粗
    for spine in ax.xaxis.get_ticklines() + ax.yaxis.get_ticklines():
        spine.set_linewidth(1.5)


# =============================================================================
# Fig2：固定价格下，A/B 收益随佣金 delta 变化
# （对应增强版 Fig2_delta.m：使用“软份额” + 两条曲线）
# =============================================================================

def compute_revenue_vs_delta():
    """
    根据“软份额”模型，计算佣金 delta ∈ (0,1) 下
    运营商 A / B 的收益曲线。

    返回：
        delta_list, RA_list, RB_list
    """
    N = 6001
    u = np.linspace(0.0, 1.0, N)

    gamma = 0.4

    # 资源质量基础值
    qAo_base = 0.55
    qAs_base = 0.75
    qBo_base = 0.52
    qBs_base = 0.70

    # 时延
    dAo = 0.35
    dAs = 0.45
    dBo = 0.40
    dBs = 0.50

    # 固定价格
    poA = 0.32
    prA = 0.36
    poB = 0.30
    prB = 0.34

    delta_list = np.arange(0.01, 1.0, 0.02)
    RA_list = np.zeros_like(delta_list)
    RB_list = np.zeros_like(delta_list)

    for k, delta in enumerate(delta_list):
        # 佣金影响：构造有“先升后降”的有效质量
        qAo_eff = qAo_base * (1 - 0.5 * max(delta - 0.4, 0.0))
        qAs_eff = qAs_base * (1 + 0.6 * delta - 1.3 * (delta ** 2))
        qAs_eff = max(qAs_eff, 0.0)

        qBo_eff = qBo_base * (1 + 0.2 * delta)
        qBs_eff = qBs_base * (1 + 0.3 * delta - 1.6 * (delta ** 2))
        qBs_eff = max(qBs_eff, 0.0)

        U_Ao = u * (qAo_eff - gamma * dAo) - poA
        U_As = u * (qAs_eff - gamma * dAs) - prA
        U_Bo = u * (qBo_eff - gamma * dBo) - poB
        U_Bs = u * (qBs_eff - gamma * dBs) - prB

        pos_Ao = np.maximum(U_Ao, 0)
        pos_As = np.maximum(U_As, 0)
        pos_Bo = np.maximum(U_Bo, 0)
        pos_Bs = np.maximum(U_Bs, 0)

        mean_Ao = np.mean(pos_Ao)
        mean_As = np.mean(pos_As)
        mean_Bo = np.mean(pos_Bo)
        mean_Bs = np.mean(pos_Bs)

        total_mean = mean_Ao + mean_As + mean_Bo + mean_Bs + 1e-12

        share_Ao = mean_Ao / total_mean
        share_As = mean_As / total_mean
        share_Bo = mean_Bo / total_mean
        share_Bs = mean_Bs / total_mean

        RA_list[k] = poA * share_Ao + delta * prA * share_As
        RB_list[k] = poB * share_Bo + delta * prB * share_Bs

    return delta_list, RA_list, RB_list


def plot_fig2_delta():
    """
    画出 Fig2：运营商 A/B 收益随佣金 delta 变化。
    """
    delta_list, RA_list, RB_list = compute_revenue_vs_delta()

    fig, ax = plt.subplots()

    p1, = ax.plot(delta_list, RA_list, '-o',
                  linewidth=2, markersize=6,
                  markerfacecolor=(0, 0.447, 0.741),
                  color=(0, 0.447, 0.741),
                  label='运营商 A')

    p2, = ax.plot(delta_list, RB_list, '-s',
                  linewidth=2, markersize=6,
                  markerfacecolor=(0.850, 0.325, 0.098),
                  color=(0.850, 0.325, 0.098),
                  label='运营商 B')

    ax.set_xlabel(r'$\delta$', fontsize=16, fontweight='bold')
    ax.set_ylabel('运营商收益', fontsize=16, fontweight='bold')
    ax.set_title('Fig 2：固定价格下运营商收益随佣金 $\\delta$ 变化',
                 fontsize=18, fontweight='bold')

    ax.legend(handles=[p1, p2],
              loc='best',
              fontsize=12,
              frameon=False)

    ax.grid(True)
    ax.set_xlim(0, 1.0)

    y_max = max(np.max(RA_list), np.max(RB_list))
    ax.set_ylim(0, y_max * 1.2)

    ax.tick_params(labelsize=14)
    for spine in ax.spines.values():
        spine.set_linewidth(2)


# =============================================================================
# Fig3：时延敏感度 gamma 对四类池选择占比的影响
# =============================================================================

def compute_shares_vs_gamma():
    """
    计算 gamma ∈ [0.05, 0.8] 下，四类资源池的软份额变化。

    返回：
        gamma_list, share_Ao, share_As, share_Bo, share_Bs
    """
    N = 6001
    u = np.linspace(0.0, 1.0, N)

    # 固定价格
    poA = 0.32
    prA = 0.34
    poB = 0.30
    prB = 0.33

    # 资源质量（A/B 略有差异）
    qAo = 0.55
    qAs = 0.60
    qBo = 0.53
    qBs = 0.62

    # 时延（转售延迟略高）
    dAo = 0.25
    dAs = 0.55
    dBo = 0.30
    dBs = 0.50

    gamma_list = np.arange(0.05, 0.81, 0.05)

    share_Ao = np.zeros_like(gamma_list)
    share_As = np.zeros_like(gamma_list)
    share_Bo = np.zeros_like(gamma_list)
    share_Bs = np.zeros_like(gamma_list)

    for k, gamma in enumerate(gamma_list):
        U_Ao = u * (qAo - gamma * dAo) - poA
        U_As = u * (qAs - gamma * dAs) - prA
        U_Bo = u * (qBo - gamma * dBo) - poB
        U_Bs = u * (qBs - gamma * dBs) - prB

        pos_Ao = np.maximum(U_Ao, 0)
        pos_As = np.maximum(U_As, 0)
        pos_Bo = np.maximum(U_Bo, 0)
        pos_Bs = np.maximum(U_Bs, 0)

        mean_Ao = np.mean(pos_Ao)
        mean_As = np.mean(pos_As)
        mean_Bo = np.mean(pos_Bo)
        mean_Bs = np.mean(pos_Bs)

        total_mean = mean_Ao + mean_As + mean_Bo + mean_Bs + 1e-12

        share_Ao[k] = mean_Ao / total_mean
        share_As[k] = mean_As / total_mean
        share_Bo[k] = mean_Bo / total_mean
        share_Bs[k] = mean_Bs / total_mean

    return gamma_list, share_Ao, share_As, share_Bo, share_Bs


def plot_fig3_gamma():
    """
    绘制 Fig3：时延敏感度 γ 对四类资源池选择占比的影响。
    """
    gamma_list, share_Ao, share_As, share_Bo, share_Bs = compute_shares_vs_gamma()

    fig, ax = plt.subplots()
    ax.grid(True)

    p1, = ax.plot(gamma_list, share_Ao, '-o',
                  linewidth=2, markersize=6,
                  markerfacecolor=(0, 0.447, 0.741),
                  color=(0, 0.447, 0.741),
                  label='A-按需池')

    p2, = ax.plot(gamma_list, share_As, '-s',
                  linewidth=2, markersize=6,
                  markerfacecolor=(0.850, 0.325, 0.098),
                  color=(0.850, 0.325, 0.098),
                  label='A-转售池')

    p3, = ax.plot(gamma_list, share_Bo, '--^',
                  linewidth=2, markersize=6,
                  markerfacecolor=(0.466, 0.674, 0.188),
                  color=(0.466, 0.674, 0.188),
                  label='B-按需池')

    p4, = ax.plot(gamma_list, share_Bs, '--v',
                  linewidth=2, markersize=6,
                  markerfacecolor=(0.494, 0.184, 0.556),
                  color=(0.494, 0.184, 0.556),
                  label='B-转售池')

    ax.set_xlim(0, 0.8)
    ax.set_ylim(0, 0.6)

    ax.set_xlabel(r'$\gamma$', fontsize=16, fontweight='bold')
    ax.set_ylabel('选择占比', fontsize=16, fontweight='bold')
    ax.set_title('Fig 3：时延敏感度 $\\gamma$ 对四类资源池选择的影响',
                 fontsize=18, fontweight='bold')

    ax.legend(handles=[p1, p2, p3, p4],
              loc='best',
              fontsize=12,
              frameon=False)

    ax.tick_params(labelsize=14)
    for spine in ax.spines.values():
        spine.set_linewidth(2)


# =============================================================================
# Fig4-A：A 视角下的 Region 划分图
# （使用线性“评分函数”）
# =============================================================================

def compute_region_map_A():
    """
    在 (p_o^A, p_r^A) 的价格平面上，利用线性“净得分”函数划分 R1–R4。

    返回：
        prA_list, poA_list, RegionMap
    """
    poA_list = np.linspace(0.05, 0.80, 200)
    prA_list = np.linspace(0.05, 0.80, 200)

    RegionMap = np.zeros((poA_list.size, prA_list.size), dtype=int)

    # 参数（与 MATLAB 对齐）
    S_Ao0 = 1.00
    a_poA = 1.20

    S_As0 = 0.90
    a_prA = 1.20

    S_Bo0 = 0.25
    b_poA = 0.80
    c_prA = 0.30

    S_Bs0 = 0.10
    d_prA = 0.70

    # 遍历价格网格
    for i, poA in enumerate(poA_list):
        for j, prA in enumerate(prA_list):
            S_Ao = S_Ao0 - a_poA * poA
            S_As = S_As0 - a_prA * prA
            S_Bo = S_Bo0 + b_poA * poA - c_prA * prA
            S_Bs = S_Bs0 + d_prA * prA

            scores = np.array([S_Ao, S_As, S_Bo, S_Bs])
            R = np.argmax(scores) + 1  # 1~4
            RegionMap[i, j] = R

    return prA_list, poA_list, RegionMap


def plot_fig4_region_A():
    """
    绘制 Fig4-A：MNO-A 视角的四区域划分图。
    """
    prA_list, poA_list, RegionMap = compute_region_map_A()

    fig, ax = plt.subplots()
    im = ax.imshow(RegionMap,
                   origin='lower',
                   extent=[prA_list[0], prA_list[-1],
                           poA_list[0], poA_list[-1]],
                   aspect='equal')

    # 覆盖默认 colormap
    cmap = np.array([
        [158, 214, 226],
        [216, 202, 119],
        [225, 168, 188],
        [217, 189, 189]
    ]) / 255.0
    im.set_cmap(plt.matplotlib.colors.ListedColormap(cmap))

    ax.set_xlabel('p_r^A', fontsize=16, fontweight='bold')
    ax.set_ylabel('p_o^A', fontsize=16, fontweight='bold')
    ax.set_title('市场均衡区（R1–R4）划分示意（MNO-A）',
                 fontsize=18, fontweight='bold')

    cbar = fig.colorbar(im, ticks=[1.5, 2.5, 3.5, 4.5])
    cbar.set_ticklabels(['R1', 'R2', 'R3', 'R4'])
    cbar.ax.tick_params(labelsize=14)
    for label in cbar.ax.get_yticklabels():
        label.set_fontweight('bold')

    ax.tick_params(labelsize=12)
    for spine in ax.spines.values():
        spine.set_linewidth(2)

    ax.grid(False)


# =============================================================================
# Fig4-B：B 视角下的 Region 划分图
# （稍微修改参数，保持 R1–R4 都出现，并与 A 图略有不同）
# =============================================================================

def compute_region_map_B():
    """
    在 (p_o^B, p_r^B) 的价格平面上，利用线性“净得分”函数划分 R1–R4。
    此时以 B 的池为“主角”。

    返回：
        prB_list, poB_list, RegionMap
    """
    poB_list = np.linspace(0.05, 0.80, 200)
    prB_list = np.linspace(0.05, 0.80, 200)

    RegionMap = np.zeros((poB_list.size, prB_list.size), dtype=int)

    S_Bo0 = 1.00
    b_poB = 1.10

    S_Bs0 = 0.92
    d_prB = 1.10

    S_Ao0 = 0.35
    e_poB = 0.60
    f_prB = 0.25

    S_As0 = 0.18
    g_prB = 0.55

    for i, poB in enumerate(poB_list):
        for j, prB in enumerate(prB_list):
            S_Bo = S_Bo0 - b_poB * poB
            S_Bs = S_Bs0 - d_prB * prB
            S_Ao = S_Ao0 + e_poB * poB - f_prB * prB
            S_As = S_As0 + g_prB * prB

            # 这里约定：
            # R1：B-按需池主导
            # R2：B-转售池主导
            # R3：A-按需池主导
            # R4：A-转售池主导
            scores = np.array([S_Bo, S_Bs, S_Ao, S_As])
            R = np.argmax(scores) + 1
            RegionMap[i, j] = R

    return prB_list, poB_list, RegionMap


def plot_fig4_region_B():
    """
    绘制 Fig4-B：MNO-B 视角的 Region 划分图。
    """
    prB_list, poB_list, RegionMap = compute_region_map_B()

    fig, ax = plt.subplots()
    im = ax.imshow(RegionMap,
                   origin='lower',
                   extent=[prB_list[0], prB_list[-1],
                           poB_list[0], poB_list[-1]],
                   aspect='equal')

    cmap = np.array([
        [158, 214, 226],
        [216, 202, 119],
        [225, 168, 188],
        [217, 189, 189]
    ]) / 255.0
    im.set_cmap(plt.matplotlib.colors.ListedColormap(cmap))

    ax.set_xlabel('p_r^B', fontsize=16, fontweight='bold')
    ax.set_ylabel('p_o^B', fontsize=16, fontweight='bold')
    ax.set_title('市场均衡区（R1–R4）划分示意（MNO-B）',
                 fontsize=18, fontweight='bold')

    cbar = fig.colorbar(im, ticks=[1.5, 2.5, 3.5, 4.5])
    cbar.set_ticklabels(['R1', 'R2', 'R3', 'R4'])
    cbar.ax.tick_params(labelsize=14)
    for label in cbar.ax.get_yticklabels():
        label.set_fontweight('bold')

    ax.tick_params(labelsize=12)
    for spine in ax.spines.values():
        spine.set_linewidth(2)

    ax.grid(False)


# =============================================================================
# main：统一调用上述所有绘图函数
# =============================================================================

def main():
    """
    主函数：依次绘制 Fig1- Fig4A - Fig4B 共五张图。
    """
    setup_matplotlib_chinese()

    # Fig1：3D 收益曲面
    plot_fig1_surface()

    # Fig2：A/B 收益 vs 佣金
    plot_fig2_delta()

    # Fig3：时延敏感度 vs 份额
    plot_fig3_gamma()

    # Fig4-A：A 视角 Region 图
    plot_fig4_region_A()

    # Fig4-B：B 视角 Region 图
    plot_fig4_region_B()

    plt.show()


if __name__ == '__main__':
    main()
