%% Fig4_region_B_simple_smooth.m
% 双运营商四池市场 Region 划分示意图（R1–R4）——以运营商 B 的价格为自变量
% 仍然用细网格，让边界看起来比较平滑

clear; clc; close all;

%% 1. 扫描价格空间（运营商 B 的两个价格）
poB_list = linspace(0.05,0.80,200);   % B 的按需价 p_o^B
prB_list = linspace(0.05,0.80,200);   % B 的转售价 p_r^B

RegionMap_B = zeros(length(poB_list), length(prB_list));

%% 2. 基准参数：构造四个池的“净效用评分”
% 这里故意做成和 A 有点差异的参数，方便画出来的区域形状略有不同

% B 自己的两个池（“本方池”评分随自身价格变化而下降）
S_Bo0 = 0.95;   a_poB = 1.10;   % B-按需：S_Bo = S_Bo0 - a_poB * p_o^B
S_Bs0 = 0.85;   a_prB = 1.25;   % B-转售：S_Bs = S_Bs0 - a_prB * p_r^B

% A 侧的两个池（“对方池”评分受 B 价格的正向影响）
S_Ao0 = 0.30;   b_poB = 0.70;   c_prB = 0.25;  % A-按需：S_Ao = S_Ao0 + b_poB*p_o^B - c_prB*p_r^B
S_As0 = 0.10;   d_prB = 0.60;                  % A-转售：S_As = S_As0 + d_prB*p_r^B

% 直观解释（不用写进论文）：
% - B-按需/转售：自己涨价时评分快速下降 ⇒ 左下区域倾向某些 R；
% - A-按需：p_o^B 较大时评分升高，p_r^B 过大又会被抑制 ⇒ 中上部区域更容易归 A；
% - A-转售：p_r^B 越大越有利于 A 的转售池 ⇒ 右侧一些区域会被分给 A。

%% 3. 遍历每一个 (p_o^B, p_r^B)，判断属于哪个 Region
for ii = 1:length(poB_list)
    for jj = 1:length(prB_list)
        poB = poB_list(ii);
        prB = prB_list(jj);

        % 四类池的“净得分”
        S_Bo = S_Bo0 - a_poB * poB;
        S_Bs = S_Bs0 - a_prB * prB;
        S_Ao = S_Ao0 + b_poB * poB - c_prB * prB;
        S_As = S_As0 + d_prB * prB;

        % 这里仍然用 4 个 Region，对应 4 个池（顺序自己记一下即可）
        scores = [S_Bo, S_Bs, S_Ao, S_As];

        [~, R] = max(scores);
        RegionMap_B(ii,jj) = R;
    end
end

%% 4. 画图 & 美化
figure;
imagesc(prB_list, poB_list, RegionMap_B);
set(gca,'YDir','normal');

xlabel('p_r^B','FontSize',16,'FontWeight','bold');
ylabel('p_o^B','FontSize',16,'FontWeight','bold');
title('市场均衡区（R1–R4）划分示意', ...
    'FontSize',18,'FontWeight','bold');

% 用和 A 图一致的配色，方便对比
cmap = [158 214 226;   % R1
        216 202 119;   % R2
        225 168 188;   % R3
        217 189 189] ./ 255;
colormap(cmap);

cb = colorbar('Ticks',[1 2 3 4], ...
              'TickLabels',{'R1','R2','R3','R4'});
cb.FontSize = 14;
cb.FontWeight = 'bold';

set(gca,'LineWidth',2, ...
        'FontSize',14, ...
        'FontWeight','bold');

axis tight;
axis square;
grid off;
