%% Fig3_gamma.m
% 双运营商，时延敏感度 gamma 对四类资源池选择占比的影响
%（软份额 + 四条曲线更集中、美观版）

clear; clc; close all;

%% 1. 基本设置
N = 6001;
u = linspace(0,1,N);     % 愿付值 u ~ U[0,1]

% 固定价格：让 A、B 略有差异，但不至于谁压死谁
poA = 0.32;  prA = 0.34;   % A 的按需价、转售价
poB = 0.30;  prB = 0.33;   % B 的按需价、转售价（略贵一点）

% 资源质量：四个池的质量差别缩小，让占比更集中
qAo = 0.55; qAs = 0.60;   % A：转售质量略高
qBo = 0.53; qBs = 0.62;   % B：转售质量稍高，但优势没有之前那么大

% 时延：B-转售的延迟稍微再加大一点
dAo = 0.25; dAs = 0.55;
dBo = 0.30; dBs = 0.50;

% 扫描的时延敏感度 gamma（集中在 0~0.8）
gamma_list = 0.05:0.05:0.8;

share_Ao = zeros(size(gamma_list));
share_As = zeros(size(gamma_list));
share_Bo = zeros(size(gamma_list));
share_Bs = zeros(size(gamma_list));

%% 2. 计算在每个 gamma 下的“软份额”
for k = 1:length(gamma_list)
    gamma = gamma_list(k);

    % 四类池效用：U = u * (q - gamma * d) - p
    U_Ao = u.*(qAo - gamma*dAo) - poA;
    U_As = u.*(qAs - gamma*dAs) - prA;
    U_Bo = u.*(qBo - gamma*dBo) - poB;
    U_Bs = u.*(qBs - gamma*dBs) - prB;

    % 只统计正效用部分，作“平均效用”
    pos_Ao = max(U_Ao, 0);
    pos_As = max(U_As, 0);
    pos_Bo = max(U_Bo, 0);
    pos_Bs = max(U_Bs, 0);

    mean_Ao = mean(pos_Ao);
    mean_As = mean(pos_As);
    mean_Bo = mean(pos_Bo);
    mean_Bs = mean(pos_Bs);

    total_mean = mean_Ao + mean_As + mean_Bo + mean_Bs + eps; % 防止除零

    share_Ao(k) = mean_Ao / total_mean;
    share_As(k) = mean_As / total_mean;
    share_Bo(k) = mean_Bo / total_mean;
    share_Bs(k) = mean_Bs / total_mean;
end

%% 3. 作图 & 美化

figure; hold on;

p1 = plot(gamma_list, share_Ao, '-o', ...
    'LineWidth',2, 'MarkerSize',6, ...
    'MarkerFaceColor',[0 0.447 0.741], ...
    'Color',[0 0.447 0.741]);
p2 = plot(gamma_list, share_As, '-s', ...
    'LineWidth',2, 'MarkerSize',6, ...
    'MarkerFaceColor',[0.850 0.325 0.098], ...
    'Color',[0.850 0.325 0.098]);
p3 = plot(gamma_list, share_Bo, '--^', ...
    'LineWidth',2, 'MarkerSize',6, ...
    'MarkerFaceColor',[0.466 0.674 0.188], ...
    'Color',[0.466 0.674 0.188]);
p4 = plot(gamma_list, share_Bs, '--v', ...
    'LineWidth',2, 'MarkerSize',6, ...
    'MarkerFaceColor',[0.494 0.184 0.556], ...
    'Color',[0.494 0.184 0.556]);

xlim([0 0.8]);          % 只看 0~0.8 这段
ylim([0 0.6]);          % 四条线集中在 0~0.6，更紧凑

xlabel('\gamma','FontSize',16,'FontWeight','bold');
ylabel('选择占比','FontSize',16,'FontWeight','bold');
title('时延敏感度 \gamma 对四类资源池选择的影响', ...
      'FontSize',18,'FontWeight','bold');

legend([p1 p2 p3 p4], ...
       {'A-按需池','A-转售池','B-按需池','B-转售池'}, ...
       'Location','best', ...
       'FontSize',12,'FontWeight','bold','Box','off');

grid on;

set(gca,'LineWidth',2, ...        % 坐标轴粗一点
        'FontSize',14, ...
        'FontWeight','bold');
