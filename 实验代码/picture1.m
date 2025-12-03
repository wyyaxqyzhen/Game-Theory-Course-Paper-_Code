%% Fig1_surface_pretty.m
% 双运营商，运营商A收益 R_A 随 (p_o^A, p_r^A) 的变化（美化版）

clear; clc; close all;

%% 1. 基本参数（已调好，图会比较平滑好看）
N = 4001;                   % 愿付值采样点
u = linspace(0,1,N);        % u ~ U[0,1]

gamma = 0.30;               % 时延敏感度（稍小一点，避免大面积 U<=0）
delta = 0.30;               % 抽成比例

% 资源质量（越大越好）
qAo      = 0.70;            % A 按需质量
qAs_base = 0.50;            % A 转售基础质量
qBo      = 0.65;            % B 按需质量
qBs      = 0.55;            % B 转售质量

% 时延（越大越差）
dAo = 0.30;                 % A 按需时延
dAs = 0.50;                 % A 转售时延
dBo = 0.40;                 % B 按需时延
dBs = 0.60;                 % B 转售时延

% A 的价格扫描（用 linspace 让网格更细一些）
poA_list = linspace(0.05,0.80,30);   % p_o^A
prA_list = linspace(0.05,0.80,30);   % p_r^A

% B 的价格固定成中等水平
poB = 0.35;
prB = 0.30;

RA_surf = zeros(length(poA_list), length(prA_list));

%% 2. 计算每个 (p_o^A, p_r^A) 下的 R_A
for ii = 1:length(poA_list)
    for jj = 1:length(prA_list)

        poA = poA_list(ii);
        prA = prA_list(jj);

        % 转售质量随价格提高（模拟“贵一点质量更好”）
        qAs = qAs_base + 0.35 * (prA / max(prA_list));   % 0.35 可根据效果再微调

        % 四类池效用：U = u*(q - gamma*d) - p
        U_Ao = u.*(qAo - gamma*dAo) - poA;
        U_As = u.*(qAs - gamma*dAs) - prA;
        U_Bo = u.*(qBo - gamma*dBo) - poB;
        U_Bs = u.*(qBs - gamma*dBs) - prB;

        U_all = [U_Ao; U_As; U_Bo; U_Bs; zeros(1,N)];
        [Umax, idx] = max(U_all, [], 1);

        choose_Ao = mean((idx==1) & (Umax>0));
        choose_As = mean((idx==2) & (Umax>0));

        % A 的收益：按需收入 + 抽成收入
        RA = poA * choose_Ao + delta * prA * choose_As;
        RA_surf(ii,jj) = RA;
    end
end

%% 3. 画 3D 曲面并美化

[PR, PO] = meshgrid(prA_list, poA_list);   % X=PR, Y=PO 对应图中的轴

figure;
surf(PR, PO, RA_surf, 'EdgeColor','none');   % 去掉网格线，让曲面更光滑
colormap(turbo);                             % 比默认 jet 更好看
colorbar;

xlabel('p_r^m', 'FontSize',14,'FontWeight','bold');
ylabel('p_o^m', 'FontSize',14,'FontWeight','bold');
zlabel('R_m',   'FontSize',14,'FontWeight','bold');
title('运营商(A,B)收益随 (p_o^m, p_r^m) 变化', ...
      'FontSize',16,'FontWeight','bold');

set(gca,'LineWidth',1.8, ...      % 坐标轴更粗
        'FontSize',13, ...
        'FontWeight','bold');

view(135,30);    % 合适的观察角
grid on;
