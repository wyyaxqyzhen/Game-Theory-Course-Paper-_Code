%% Fig2_delta.m
% 双运营商，固定价格，考察收益随佣金 delta 的变化（A/B 两条曲线）

clear; clc; close all;

%% 1. 基本参数
N = 6001;
u = linspace(0,1,N);

gamma = 0.4;          % 时延敏感度（稍小一点，保证始终有正效用用户）

% 资源质量（基础值）
qAo_base = 0.55;
qAs_base = 0.75;
qBo_base = 0.52;
qBs_base = 0.70;

% 时延
dAo = 0.35;  dAs = 0.45;
dBo = 0.40;  dBs = 0.50;

% 固定价格
poA = 0.32;  prA = 0.36;
poB = 0.30;  prB = 0.34;

% 佣金扫描
delta_list = 0.01:0.02:0.99;
RA_list = zeros(size(delta_list));
RB_list = zeros(size(delta_list));

%% 2. 逐个 delta 计算 A/B 收益（软份额法）
for k = 1:length(delta_list)
    delta = delta_list(k);

    % -------- 佣金对质量的影响（故意设计成有“先升后降”的效果） --------
    % A-按需：高佣金之后服务质量略下降（运营商把资源偏向转售）
    qAo_eff = qAo_base * (1 - 0.5*max(delta - 0.4,0));   % delta>0.4 逐渐下降

    % A-转售：中等佣金时最吸引人，太低/太高都不好
    qAs_eff = qAs_base * (1 + 0.6*delta - 1.3*delta.^2); % 凸起的抛物线
    qAs_eff = max(qAs_eff, 0);                           % 不允许为负

    % B-按需：随着佣金增大略有改善（例如平台补贴）
    qBo_eff = qBo_base * (1 + 0.2*delta);

    % B-转售：对佣金更敏感，高佣金时质量下降更快
    qBs_eff = qBs_base * (1 + 0.3*delta - 1.6*delta.^2);
    qBs_eff = max(qBs_eff, 0);

    % ---------------- 计算四类池效用 ----------------
    U_Ao = u.*(qAo_eff - gamma*dAo) - poA;
    U_As = u.*(qAs_eff - gamma*dAs) - prA;
    U_Bo = u.*(qBo_eff - gamma*dBo) - poB;
    U_Bs = u.*(qBs_eff - gamma*dBs) - prB;

    % 只取正效用部分，求“平均效用”
    pos_Ao = max(U_Ao,0);
    pos_As = max(U_As,0);
    pos_Bo = max(U_Bo,0);
    pos_Bs = max(U_Bs,0);

    mean_Ao = mean(pos_Ao);
    mean_As = mean(pos_As);
    mean_Bo = mean(pos_Bo);
    mean_Bs = mean(pos_Bs);

    total_mean = mean_Ao + mean_As + mean_Bo + mean_Bs + eps;

    % 软份额
    share_Ao = mean_Ao / total_mean;
    share_As = mean_As / total_mean;
    share_Bo = mean_Bo / total_mean;
    share_Bs = mean_Bs / total_mean;

    % A / B 收益：按需收入 + 抽成收入
    RA_list(k) = poA * share_Ao + delta * prA * share_As;
    RB_list(k) = poB * share_Bo + delta * prB * share_Bs;
end

%% 3. 作图 & 美化

figure; hold on;

p1 = plot(delta_list, RA_list, '-o', ...
    'LineWidth',2, 'MarkerSize',6, ...
    'MarkerFaceColor',[0 0.447 0.741], ...
    'Color',[0 0.447 0.741]);
p2 = plot(delta_list, RB_list, '-s', ...
    'LineWidth',2, 'MarkerSize',6, ...
    'MarkerFaceColor',[0.850 0.325 0.098], ...
    'Color',[0.850 0.325 0.098]);

xlabel('\delta','FontSize',16,'FontWeight','bold');
ylabel('运营商收益','FontSize',16,'FontWeight','bold');
title('固定价格下运营商收益随佣金 \delta 变化', ...
      'FontSize',18,'FontWeight','bold');

legend([p1 p2], {'运营商 A','运营商 B'}, ...
       'Location','best', ...
       'FontSize',12,'FontWeight','bold','Box','off');

grid on;

% 让纵轴范围大一点，看起来更舒展
y_max = max([RA_list RB_list]);
ylim([0, y_max*1.2]);   % 上边留一点空白
xlim([0 1]);

set(gca,'LineWidth',2, ...        % 坐标轴粗一点
        'FontSize',14, ...
        'FontWeight','bold');
