%% Fig4_region_simple_smooth.m
% 双运营商四池市场 Region 划分示意图（R1–R4），
% 使用更细的价格网格，让边界看起来更平滑像直线

clear; clc; close all;

%% 1. 扫描价格空间（运营商 A 的两个价格）
% 这里用 linspace 取 200 个点，步长大约 0.0038，比原来的 0.02 细很多
poA_list = linspace(0.05,0.80,200);   % A 的按需价 p_o^A
prA_list = linspace(0.05,0.80,200);   % A 的转售价 p_r^A

RegionMap = zeros(length(poA_list), length(prA_list));

%% 2. 基准参数：构造四个池的“净效用评分”
% 可以理解为：q - γd 的组合 + B 侧的固定价格影响
S_Ao0 = 1.00;   a_poA = 1.20;       % A-按需：S_Ao = S_Ao0 - a_poA * p_o^A
S_As0 = 0.90;   a_prA = 1.20;       % A-转售：S_As = S_As0 - a_prA * p_r^A

S_Bo0 = 0.25;   b_poA = 0.80; c_prA = 0.30;   % B-按需：S_Bo = S_Bo0 + b_poA*p_o^A - c_prA*p_r^A
S_Bs0 = 0.10;   d_prA = 0.70;                % B-转售：S_Bs = S_Bs0 + d_prA*p_r^A

% 说明（不用写进论文）：
%  - A-按需：p_o^A 小时评分高，p_o^A 大时迅速降低 ⇒ 下方区域倾向 R1；
%  - A-转售：p_r^A 小时评分高 ⇒ 左侧区域倾向 R2；
%  - B-按需：p_o^A 增大、p_r^A 适中时评分上升 ⇒ 中间偏上的区域 R3；
%  - B-转售：p_r^A 增大评分上升 ⇒ 右上角区域 R4。

%% 3. 遍历每一个 (p_o^A, p_r^A)，判断属于哪个 Region
for ii = 1:length(poA_list)
    for jj = 1:length(prA_list)

        poA = poA_list(ii);
        prA = prA_list(jj);

        % 四类池的“净得分”（代表性用户的净效用）
        S_Ao = S_Ao0 - a_poA * poA;
        S_As = S_As0 - a_prA * prA;
        S_Bo = S_Bo0 + b_poA * poA - c_prA * prA;
        S_Bs = S_Bs0 + d_prA * prA;

        scores = [S_Ao, S_As, S_Bo, S_Bs];

        % Region：谁的得分最高，就归哪个区域
        [~, R] = max(scores);
        RegionMap(ii,jj) = R;
    end
end

%% 4. 画图 & 美化


figure;
imagesc(prA_list, poA_list, RegionMap);
set(gca,'YDir','normal');

% 加粗坐标轴标签
xlabel('p_r^A','FontSize',16,'FontWeight','bold');
ylabel('p_o^A','FontSize',16,'FontWeight','bold');
title('市场均衡区（R1–R4）划分示意', ...
      'FontSize',18,'FontWeight','bold');

% 更“浓”的颜色：几乎纯色
cmap = [158 214 226;   % R1
        216 202 119;   % R2
        225 168 188;   % R3
        217 189 189] ./ 255;

colormap(cmap);

cb = colorbar('Ticks',[1 2 3 4], ...
              'TickLabels',{'R1','R2','R3','R4'});
cb.FontSize   = 14;
cb.FontWeight = 'bold';

% 坐标轴线加粗、刻度字体加粗
set(gca,'LineWidth',2, ...           % 坐标轴线粗细
        'FontSize',14, ...           % 刻度字号
        'FontWeight','bold');        % 刻度字体加粗

axis tight; axis square; grid off;
