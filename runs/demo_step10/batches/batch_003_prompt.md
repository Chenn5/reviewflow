# GPT Pro 文献智能分类任务（备用分批模式）

你正在执行 AI 综述项目中的“文献智能分类到具体章节”。

重要边界：你只负责分类判断和核心贡献提炼，不要尝试写入 Zotero；本地程序会根据你输出的表格同步 Zotero 标签和笔记。

## 综述题目

Rationalizing and Designing Interfaces in All-Solid-State Batteries via a Data-Driven Multiscale Framework

## 可用章节号

2.1 固态电解质的高通量筛选
2.2 界面保护层与复合材料的智能设计
3.1 离子传输动力学与空间电荷效应
3.2 界面反应演化与化学稳定性
3.3 机械失效机制与枝晶生长调控
4.1 先进界面表征与结构分析
4.2 性能预测与制造工艺优化

## 完整大纲

Rationalizing and Designing Interfaces in All-Solid-State Batteries via a Data-Driven Multiscale Framework
第一章 引言

第二章 数据驱动的界面材料发现与设计

2.1 固态电解质的高通量筛选 (支撑文献不低于 25 篇) 本节重点讨论利用机器学习加速各类固态电解质（氧化物、硫化物、卤化物等）的发现。涵盖基于晶体结构、离子电导率和电化学窗口的高通量筛选策略，以及新型超离子导体的预测。

2.2 界面保护层与复合材料的智能设计 (支撑文献不低于 30 篇) 本节探讨利用ML设计人工固体电解质界面（ASEI）和正负极涂层，以解决界面兼容性问题。同时包括复合电解质中填料与聚合物基体的匹配优化，以及掺杂策略对界面稳定性的提升。

第三章 界面机理的原子级机器学习解析

3.1 离子传输动力学与空间电荷效应 (支撑文献不低于 25 篇) 本节聚焦于利用机器学习势函数（MLP）和分子动力学（MD）模拟揭示界面离子传输机制。重点分析晶界扩散、空间电荷层（SCL）形成以及微观结构（如孔隙、缺陷）对离子电导率的影响。

3.2 界面反应演化与化学稳定性 (支撑文献不低于 15 篇) 本节阐述利用ML辅助的原子模拟研究固-固界面处的化学反应路径、SEI生长机制及降解过程。包括对界面副反应产物的预测以及氧化还原稳定性的评估。

3.3 机械失效机制与枝晶生长调控 (支撑文献不低于 15 篇) 本节分析机器学习在理解界面力学行为中的应用，包括应力分布、接触失效、裂纹扩展以及锂枝晶的形核与生长机制。探讨如何通过材料设计缓解机械应力并抑制枝晶穿透。

第四章 智能表征、诊断与工艺优化

4.1 先进界面表征与结构分析 (支撑文献不低于 10 篇) 本节介绍深度学习在处理界面表征数据（如冷冻电镜、CT、XPS、ToF-SIMS）中的应用。涵盖从图像分割到光谱解析的技术，以实现对界面微观结构的精准重构和成分识别。

4.2 性能预测与制造工艺优化 (支撑文献不低于 20 篇) 本节讨论基于数据驱动的电池全生命周期管理与制造优化。包括利用ML预测电池健康状态（SOH）、界面阻抗演变，以及优化电极结构设计和制造参数（如堆叠压力、烧结条件）。

结论与展望

[1] Y. You, D. Zhang, Z. Wu, et al., Nat. Commun. 2025, 16, 4630.
[2] B. Y. Li, V. Karan, A. D. Kaplan, et al., J. Phys. Chem. C 2025, 129, 16043.
[3] Y. Wang, J. Shi, H. Gao, et al., Adv. Energy Mater. 2025, 15, 2501616.
[4] W. Hou, D. Li, G. Zhang, et al., Adv. Funct. Mater. 2025, e24886.
[5] Y. An, T. Hu, Q. Pang, et al., ACS Nano 2025, 19, 14262.
[6] J. Shen, J. Chen, X. Xu, et al., Angew. Chem. Int. Ed. 2025, 64, e202419367.
[7] F. Ren, Y. Wu, W. Zuo, et al., Energy Environ. Sci. 2024, 17, 2743.
[8] B. Deng, P. Zhong, K. Jun, et al., Nat. Mach. Intell. 2023, 5, 1031.
[9] T. Lee, J. Qi, C. A. Gadre, et al., Nat. Commun. 2023, 14, 1940.
[10] F. Li, X. Cheng, G. Lu, et al., J. Am. Chem. Soc. 2023, 145, 27774.






## 输出格式

请严格输出 CSV 代码块，不要输出解释，不要输出 Markdown 表格。CSV 首行必须是：

编号,ZoteroKey,Zotero快速定位标识,最直接相关章节,间接相关章节,核心贡献与应用点,置信度,分类理由

## 分类规则

1. 每篇文献必须输出一行，不得遗漏，不得合并。
2. 行顺序必须与输入论文清单顺序完全一致。
3. “编号”和“ZoteroKey”必须逐字照抄输入。
4. 判断依据主要是标题和摘要。
5. “最直接相关章节”必须精确到 x.x 子章节，只能从“可用章节号”里选。
6. “间接相关章节”可以填 0 个、1 个或多个 x.x 子章节；多个章节用中文分号“；”分隔；没有则填“无”。
7. 相关性等级为 D 或明显无关的文献，最直接相关章节和间接相关章节都填“无”。
8. “核心贡献与应用点”必须说明该论文如何用于最直接相关章节写作，不要只复述摘要。
9. “置信度”用 0-1 小数；低于 0.65 表示后续需要人工复核。
10. 分类理由要简洁，说明标题/摘要中的哪些线索支持该分类。
11. 不要臆测摘要中没有的信息。

## 本批论文清单

### RE101
- ZoteroKey: QETFTTAT
- 相关性等级: B
- 发表年份: 2022
- 作者: Kim, S.Y.; Li, J.
- 标题: Machine learning of metal-ceramic wettability
- 期刊: Journal of Materiomics
- DOI: 10.1016/j.jmat.2021.03.014
- 摘要: The adhesion and wetting between metal and ceramic is a basic problem in materials science and engineering. For example, past materials selection for metal-ceramic composites has relied on random trials and heuristics due to a limited understanding of their adhesion; the large chemical/structural variability that such interfaces can have hinders the identification of the governing factors. Here based on literature data, we have developed a database with ∼1,000 experimentally measured wetting angles at different temperatures and atmospheric conditions, and come up with a model for the wettability of ionocovalent ceramics (ICs) by metals using a machine learning (ML) algorithm. The random forest model uses the testing temperature and ∼40 features generated based on the chemical compositions of the metal and the ceramic as predictors and exhibits strong predictive power with an R2 of ∼0.86. Moreover, this model and the featurization code are integrated into a single computational pipeline to enable (1) predicting metal-IC wettability of interest and (2) high-throughput searching of ICs with the desired wettability by certain metals in the entire Inorganic Crystallographic Structure Database. As a demonstration of this pipeline, the wettability of a Li-ion and electron insulator (LEI), CaO, by molten Li is estimated and compared with ab initio molecular dynamics simulation result. This ML pipeline can serve as a practical tool for methodical design of materials in systems where certain metal-ceramic wettability is desired. © 2021 The Chinese Ceramic Society

### RE102
- ZoteroKey: L2BB36Y2
- 相关性等级: B
- 发表年份: 2024
- 作者: Kireeva, N.V.; Tsivadze, A.Y.
- 标题: Using machine learning towards enhancement of electrochemical activity in OER/ORR half-reactions of MXene cathode materials for Li-air batteries
- 期刊: Solid State Ionics
- DOI: 10.1016/j.ssi.2024.116742
- 摘要: Metal-air batteries are the target of the ever-growing interest as considering as the new “lead” technology among the most promising electrochemical energy storage solutions. The projected energy density of lithium-air batteries considered in this study exceeds current commercial lithium-ion batteries by more than three times. In this study, we consider the characteristics of MXenes, 2D layered phases with such attractive characteristics as a high specific surface area with the numerous active reaction centers, mechanical strength, the diverse functional characteristics and the perspectives of scalability of their production, which are of importance for the practical realization of Li-air batteries of different architecture. The formation of the phases of complex content and structure inherent to pseudomorphism at the interface, as it is actual for the objects of our study, allows one to conclude that it is necessary to consider the processes that occur at the interfaces of lithium-air battery cathodes in direct relation to the cathode material used. Machine learning methods were involved in model development for (i) MXenes predicting the electrochemical phase diagrams, Pourbaix diagrams, which circumscribe the stability window of MXenes of certain composition formed with synthesis-defined terminations as a function of pH and U<inf>SHE</inf> for single and double MXenes and (ii) the elastic characteristics of MAX phases, precursors of MXenes, to assess the commensurability of the interface of MXene cathode materials and Li<inf>2</inf>O<inf>2</inf> phase as well as the prospects of using target MXene compositions combined with the solid electrolyte materials of different families for employing in all-solid-state Li-air batteries. The obtained models demonstrate high predictive performance that argue on the possibility to use them for rational screening of new phases with desired functional characteristics. © 2024

### RE103
- ZoteroKey: W2PYYLRQ
- 相关性等级: A
- 发表年份: 2023
- 作者: Kireeva, N.V.; Tsivadze, A.Y.; Pervov, V.S.
- 标题: Modeling ionic conductivity and activation energy in garnet-structured solid electrolytes: the role of composition, grain boundaries and processing
- 期刊: Solid State Ionics
- DOI: 10.1016/j.ssi.2023.116293
- 摘要: All-solid-state batteries (ASSBs) are one of the most forthcoming elements of the electrochemical energy systems of new generation. One of the most attractive perspectives of using all-solid-state batteries as the platform for energy storage is the increased safety, energy density and possible device miniaturization. During the last decades the intensive research of the solid state electrolyte materials has been observed. Among the most investigated and attractive candidates for Li-ion batteries one can distinguish the garnet-structured solid electrolytes, NASICONs, LGPS, amorphous LiPON electrolytes and argyrodites. Despite the ever-growing interest to ASSB technologies there is a room in their chemistry to be explored, particularly, concerning the aspects of the defects, lattice dynamics, strain, grain-boundaries and facet-engineering. The aim of this study is to investigate the impact of composition, grain boundaries and the synthesis on the Li-ion conductivity and activation energy values in garnet-structured solid electrolytes based on the experimental data and the results of machine learning analysis. © 2023

### RE104
- ZoteroKey: URI5XHUK
- 相关性等级: A
- 发表年份: 2023
- 作者: Kireeva, N.V.; Tsivadze, A.Y.; Pervov, V.S.
- 标题: Predicting ionic conductivity in thin films of garnet electrolytes using machine learning
- 期刊: Batteries
- DOI: 10.3390/batteries9090430
- 摘要: All-solid-state batteries (ASSBs) are the important attributes of the forthcoming technologies for electrochemical energy storage. A key element of ASSBs is the solid electrolyte materials. Garnets are considered promising candidates for solid electrolytes of ASSBs due to their chemical stability with Li metal anodes, reasonable kinetic characteristics ((Formula presented.) (Formula presented.) ∼ 10 (Formula presented.) –10 (Formula presented.) S · cm (Formula presented.)) and a wide electrochemical window. This study is aimed at the analysis of the experimental data available for garnet thin films, examining the ionic conductivity through the film/substrate lattice mismatch, the elastic properties and the difference in the thermal expansion characteristics of the film and the substrate, the deposition temperature of the film, and the melting point and the dielectric constant of the substrate. Based on the results of this analysis and by introducing the corresponding characteristics involved as the descriptors, the quantitative models for predicting the ionic conductivity values were developed. Some important characteristic features for ion transport in garnet films, which are primarily concerned with the film/substrate misfit, elastic properties, deposition temperature, cation segregation and the space charge effects, are discussed. © 2023 by the authors.

### RE105
- ZoteroKey: 925WM4KJ
- 相关性等级: B
- 发表年份: 2022
- 作者: Kohtz, S.; Xu, Y.; Zheng, Z.; Wang, P.
- 标题: Physics-informed machine learning model for battery state of health prognostics using partial charging segments
- 期刊: Mechanical Systems and Signal Processing
- DOI: 10.1016/j.ymssp.2022.109002
- 摘要: The accurate and efficient estimation of battery state-of-health (SoH) is an ever-significant issue for applications of lithium-ion batteries (LIBs). Physics-of-failure (PoF) and machine-learning (ML) approaches have shown success in the field of prognostics and health management. However, accurate prediction of these models depends on clear understandings of complicated underlying physics, or full access to massive historical usage data of the system, which are not always obtainable in the engineering applications. Studies on physics-informed ML frameworks have gained attention because they embed physics knowledge into ML algorithms; recently, this method has demonstrated the potential to enhance performance over traditional model-based techniques, particularly when handling highly non-linear complex systems, such as LIBs. In this study, an advanced physics-informed ML (PIML) framework is proposed for the LIB SoH estimation, which includes three steps. The physics-based finite element (FE) model is firstly used to calculate the influences of the dominating aging mode, i.e., the solide electrolyte interface (SEI) growth on anode particle surfaces, and on capacity loss of LIB under various operating conditions. Then, the FE results are fused with experimental data from NASA Ames Prognostics Center of Excellence to construct a multi-fidelity model. Lastly, the Gaussian Process Regression (GPR) model is trained to create the mapping between voltage curves and the corresponding SEI thickness. A case study with the partial charging voltage segment as input is introduced to validate the PIML framework. Overall, the framework demonstrates a favorable performance for SoH estimation, as well as providing a basis for future online estimation frameworks. © 2022 Elsevier Ltd

### RE106
- ZoteroKey: QY9KX2N8
- 相关性等级: A
- 发表年份: 2022
- 作者: Komori, C.; Ishikawa, S.; Nunoshita, K.; So, M.; Kimura, N.; Inoue, G.; Tsuge, Y.
- 标题: Stress prediction of the particle structure of all-solid-state batteries by numerical simulation and machine learning
- 期刊: Frontiers in Chemical Engineering
- DOI: 10.3389/fceng.2022.836282
- 摘要: All-Solid-state batteries (ASSBs) are non-flammable and safe and have high capacities. Thus, ASSBs are expected to be commercialized soon for use in electric vehicles. However, because the electrode active material (AM) and solid electrolyte (SE) of ASSBs are both solid particles, the contact between the particles strongly affects the battery characteristics, yet the correlation between the electrode structure and the stress at the contact surface between the solids remains unknown. Therefore, we used the results of numerical simulations as a dataset to build a machine learning model to predict the battery performance of ASSBs. Specifically, the discrete element method (DEM) was used for the numerical simulations. In these simulations, AM and SE particles were used to fill a model of the electrode, and force was applied from one direction. Thus, the stress between the particles was calculated with respect to time. Using the simulations, we obtained a sufficient data set to build a machine learning model to predict the distribution of interparticle stress, which is difficult to measure experimentally. Promisingly, the stress distribution predicted by the constructed machine learning model showed good agreement with the stress distribution calculated by DEM. © © 2022 Komori, Ishikawa, Nunoshita, So, Kimura, Inoue and Tsuge.

### RE107
- ZoteroKey: Z529QZ8A
- 相关性等级: A
- 发表年份: 2023
- 作者: Kouroudis, I.; Gößwein, M.; Gagliardi, A.
- 标题: Utilizing data-driven optimization to automate the parametrization of kinetic monte carlo models
- 期刊: Journal of Physical Chemistry A
- DOI: 10.1021/acs.jpca.3c02482
- 摘要: Kinetic Monte Carlo (kMC) simulations are a popular tool to investigate the dynamic behavior of stochastic systems. However, one major limitation is their relatively high computational costs. In the last three decades, significant effort has been put into developing methodologies to make kMC more efficient, resulting in an enhanced runtime efficiency. Nevertheless, kMC models remain computationally expensive. This is in particular an issue in complex systems with several unknown input parameters where often most of the simulation time is required for finding a suitable parametrization. A potential route for automating the parametrization of kinetic Monte Carlo models arises from coupling kMC with a data-driven approach. In this work, we equip kinetic Monte Carlo simulations with a feedback loop consisting of Gaussian Processes (GPs) and Bayesian optimization (BO) to enable a systematic and data-efficient input parametrization. We utilize the results from fast-converging kMC simulations to construct a database for training a cheap-to-evaluate surrogate model based on Gaussian processes. Combining the surrogate model with a system-specific acquisition function enables us to apply Bayesian optimization for the guided prediction of suitable input parameters. Thus, the amount of trial simulation runs can be considerably reduced facilitating an efficient utilization of arbitrary kMC models. We showcase the effectiveness of our methodology for a physical process of growing industrial relevance: the space-charge layer formation in solid-state electrolytes as it occurs in all-solid-state batteries. Our data-driven approach requires only 1-2 iterations to reconstruct the input parameters from different baseline simulations within the training data set. Moreover, we show that the methodology is even capable of accurately extrapolating into regions outside the training data set which are computationally expensive for direct kMC simulation. Concluding, we demonstrate the high accuracy of the underlying surrogate model via a full parameter space investigation eventually making the original kMC simulation obsolete. © 2023 The Authors. Published by American Chemical Society.

### RE108
- ZoteroKey: B8J3CTQV
- 相关性等级: D
- 发表年份: 1985
- 作者: Kovách, S.K.; Chornokozha, T.S.; Gorodyskii, A.V.; Vas'ko, A.T.
- 标题: MODIFICATION OF THE CdSe PHOTOELECTRODE AND THE STRUCTURE OF THE SEMICONDUCTOR-ELECTROLYTE BOUNDARY
- 期刊: Soviet Progress in Chemistry (English Translation of Ukrainskii Khimicheskii Zhurnal)
- DOI: 
- 摘要: The effect was studied of chemical etching and ionic treatment of the surface of CdSe photoelectrodes on the structure of the semiconductor electrode-sulfide-polysulfide electrolyte boundary. The potential distribution between the Helmholtz layer and the region of the space charge of the semiconductor, the density of surface electronic states, and their distribution with respect to energies, and also the capacitance of the Helmholtz layer were calculated from results of measurements of the photopotential dependence on the dark potential. The energy scheme of the CdSe-sulfide-polysulfide electrolyte boundary was constructed with consideration of the existence of a region of potentials, in which partial fixing of the Fermi level occurs. It was shown that ionic treatment decreases the concentration of surface electronic states, which leads to an increase in effectiveness of transformation of light energy.

### RE109
- ZoteroKey: 5NC9RAIP
- 相关性等级: D
- 发表年份: 2019
- 作者: Lee, J.; Kim, S.; Lee, C.
- 标题: Surface drying for brittle material coating without crack defects in large-area roll-to-roll coating system
- 期刊: International Journal of Precision Engineering and Manufacturing - Green Technology
- DOI: 10.1007/s40684-019-00104-6
- 摘要: In this study, we determined the root cause of cracks in a large-area yttria-stabilized zirconia (YSZ) coating using the roll-to-roll (R2R) slot-die coating process followed by experimental verifications. To coat brittle material without cracks, we proposed a surface drying method that maintains sufficient ductility of the dried layer to help endure bending stresses in the web transporting and winding sections. The experimental results demonstrate that the YSZ layer after surface drying has ductile characteristics and is not transferred to the roll surface in contact with the dried layer during web transport. The YSZ layer fabricated using the slot-die coating and surface drying exhibits superior roughness (6.43% of thickness of the layer) and no cracks, verifying the effectiveness of the proposed alternative. This study demonstrates that brittle materials can be fabricated using the large-area R2R coating system along with surface drying, and suggests the feasibility of the high-throughput fabrication of solid oxide fuel cells with brittle electrolyte layers. © 2019, Korean Society for Precision Engineering.

### RE110
- ZoteroKey: I6ZZPTQ9
- 相关性等级: A
- 发表年份: 2023
- 作者: Lee, T.; Qi, J.; Gadre, C.A.; Huyan, H.; Ko, S.-T.; Zuo, Y.; Du, C.; Li, J.; Aoki, T.; Wu, R.; Luo, J.; Ong, S.P.; Pan, X.
- 标题: Atomic-scale origin of the low grain-boundary resistance in perovskite solid electrolyte Li0.375Sr0.4375Ta0.75Zr0.25O3
- 期刊: Nature Communications
- DOI: 10.1038/s41467-023-37115-6
- 摘要: Oxide solid electrolytes (OSEs) have the potential to achieve improved safety and energy density for lithium-ion batteries, but their high grain-boundary (GB) resistance generally is a bottleneck. In the well-studied perovskite oxide solid electrolyte, Li<inf>3x</inf>La<inf>2/3-x</inf>TiO<inf>3</inf> (LLTO), the ionic conductivity of grain boundaries is about three orders of magnitude lower than that of the bulk. In contrast, the related Li<inf>0.375</inf>Sr<inf>0.4375</inf>Ta<inf>0.75</inf>Zr<inf>0.25</inf>O<inf>3</inf> (LSTZ0.75) perovskite exhibits low grain boundary resistance for reasons yet unknown. Here, we use aberration-corrected scanning transmission electron microscopy and spectroscopy, along with an active learning moment tensor potential, to reveal the atomic scale structure and composition of LSTZ0.75 grain boundaries. Vibrational electron energy loss spectroscopy is applied for the first time to reveal atomically resolved vibrations at grain boundaries of LSTZ0.75 and to characterize the otherwise unmeasurable Li distribution therein. We find that Li depletion, which is a major reason for the low grain boundary ionic conductivity of LLTO, is absent for the grain boundaries of LSTZ0.75. Instead, the low grain boundary resistivity of LSTZ0.75 is attributed to the formation of a nanoscale defective cubic perovskite interfacial structure that contained abundant vacancies. Our study provides new insights into the atomic scale mechanisms of low grain boundary resistivity. © 2023, The Author(s).

### RE111
- ZoteroKey: V37BQAY6
- 相关性等级: B
- 发表年份: 2014
- 作者: Leite, M.S.; Ruzmetov, D.; Li, Z.; Bendersky, L.A.; Bartelt, N.C.; Kolmakov, A.; Talin, A.A.
- 标题: Insights into capacity loss mechanisms of all-solid-state Li-ion batteries with Al anodes
- 期刊: Journal of Materials Chemistry A
- DOI: 10.1039/c4ta03716b
- 摘要: The atomistic mechanism for lithiation/delithiation in all-solid-state batteries is still an open question, and the 'holy grail' to engineer devices with extended lifetime. Here, by combining real-time scanning electron microscopy in ultra-high vacuum with electrochemical cycling, we quantify the dynamic degradation of Al anodes in Li-ion all-solid-state batteries, a promising alternative for ultra lightweight devices. We find that AlLi alloy mounds are formed on the top surface of the Al anode and that degradation of battery capacity occurs because of Li trapped in them. Our approach establishes a new platform for probing the real-time degradation of electrodes, and can be expanded to other complex systems, allowing for high throughput characterization of batteries with nanoscale resolution. © The Royal Society of Chemistry 2014.

### RE112
- ZoteroKey: Z9DVWSRZ
- 相关性等级: A
- 发表年份: 2025
- 作者: Li, B.Y.; Karan, V.; Kaplan, A.D.; Wen, M.; Persson, K.A.
- 标题: An atomistic study of reactivity in solid-state electrolyte interphase formation for Li/Li7P3S11
- 期刊: Journal of Physical Chemistry C
- DOI: 10.1021/acs.jpcc.5c03589
- 摘要: Lithium metal batteries offer superior volumetric and gravimetric specific capacities compared to those based on traditional graphite anodes. Although advancements in solid-state electrolytes address safety concerns, challenges remain, particularly regarding interphase formation in lithium metal anodes. This work presents a computational framework based on high-throughput first-principles density functional theory and machine-learning interatomic potentials (MLIPs) including automated iterative, active learning to enable robust computational exploration of interphase formation between lithium metal anodes and an inorganic solid-state electrolyte. As a demonstration, we apply the framework to a Li/Li<inf>7</inf>P<inf>3</inf>S<inf>11</inf>interface and find that it accurately identifies the experimentally observed, thermodynamically stable interphase products as well as their overall spatial arrangement within a heterogeneous, amorphous layered structure, with Li<inf>2</inf>S domains of nanocrystallinity. Our simulations show two stages, a fast and slow diffusion reaction regime, that corroborate the relative phase formation rate of Li<inf>x</inf>P, Li<inf>2</inf>S, and Li<inf>3</inf>P. Using the Onsager transport theory, we capture time-dependent ionic diffusion within the reacting interface, including cross-correlation effects. We found that cross-correlation effects between Li–P and P–S ionic motion significantly influence P-ion diffusion, making it highly sensitive to the local environment and potentially leading to “kinetic trapping” of Li–P phases. The passivation of the interface is shown as the ionic fluxes all approach zero, effectively halting interphase growth. © 2025 The Authors. Published by American Chemical Society

### RE113
- ZoteroKey: AMCU5UTS
- 相关性等级: C
- 发表年份: 2024
- 作者: Li, C.; Farrell, S.; Gilbert, B.; Zarzycki, P.
- 标题: Deep neural network surrogate for surface complexation model of metal oxide/electrolyte interface
- 期刊: Computational Materials Science
- DOI: 10.1016/j.commatsci.2024.112932
- 摘要: Hypothesis: Surface Complexation Models (SCM) are one of the most successful geochemical thermodynamics models of the speciation and charging of the mineral/electrolyte interface. However, finding unique and transferable SCM parameter values by fitting experimental data using existing numerical solvers is often challenging. We hypothesized that SCM surrogates built using Artificial Intelligence algorithms provide an alternative strategy for determining model parameter values and thus offer an ultrafast prediction of electrical double layer characteristics of metal oxide/electrolyte interface. Experiments: We generated synthetic datasets of surface charge and electrokinetic potential as a function of pH, ionic strength, varying site densities, acidity, and ion-affinities of mineral surfaces using the 2-pK Triple Layer Model - one of the most used generic SCM. We explored a wide range of types of mineral surfaces using random walks in the parameter space. Next, we trained and validated two AI surrogates using our synthetic SCM data. Findings: We showed that AI-SCM surrogates for oxide/electrolyte interfaces are possible and cost-effective. They allow ultrafast and accurate SCM parametrization using synthetic data. AI-SCM can predict thermodynamic parameters from just a few titration data points, such as ion affinities and proton binding constants. What is more, the computational strategy we presented here to surrogate geochemical models by pre-trained AI architectures is more universal and can be applied to other geochemical/thermodynamic models – replacing the computationally expensive solvers with trained AI, thus minimizing computing costs and speeding up data analysis. © 2024 The Author(s)

### RE114
- ZoteroKey: 8CTINAEL
- 相关性等级: D
- 发表年份: 2022
- 作者: Li, C.; Zarzycki, P.
- 标题: A computational pipeline to generate a synthetic dataset of metal ion sorption to oxides for AI/ML exploration
- 期刊: Frontiers in Nuclear Engineering
- DOI: 10.3389/fnuen.2022.977743
- 摘要: The charged mineral/electrolyte interfaces are ubiquitous in the surface and subsurface–including the surroundings of the geological disposal sites for radioactive waste. Therefore, understanding how ions interact with charged surfaces is critically important for predicting radionuclide mobility in the case of waste leakage. At present, the Surface Complexation Models (SCMs) are the most successful thermodynamic frameworks to describe ion retention by mineral surfaces. SCMs are interfacial speciation models that account for the effect of the electric field generated by charged surfaces on sorption equilibria. These models have been successfully used to analyze and interpret a broad range of experimental observations including potentiometric and electrokinetic titrations or spectroscopy. Unfortunately, many of the current procedures to solve and fit SCM to experimental data are not optimal, which leads to a non-transferable or non-unique description of interfacial electrostatics and consequently of the strength and extent of ion retention by mineral surfaces. Recent developments in Artificial Intelligence (AI) offer a new avenue to replace SCM solvers and fitting algorithms with trained AI surrogates. Unfortunately, there is a lack of a standardized dataset covering a wide range of SCM parameter values available for AI exploration and training–a gap filled by this study. Here, we described the computational pipeline to generate synthetic SCM data and discussed approaches to transform this dataset into AI-learnable input. First, we used this pipeline to generate a synthetic dataset of electrostatic properties for a broad range of the prototypical oxide/electrolyte interfaces. The next step is to extend this dataset to include complex radionuclide sorption and complexation, and finally, to provide trained AI architectures able to infer SCMs parameter values rapidly from experimental data. Here, we illustrated the AI-surrogate development using the ensemble learning algorithms, such as Random Forest and Gradient Boosting. These surrogate models allow a rapid prediction of the SCM model parameters, do not rely on an initial guess, and guarantee convergence in all cases. © © 2022 Li and Zarzycki.

### RE115
- ZoteroKey: ZQ27B7VL
- 相关性等级: A
- 发表年份: 2023
- 作者: Li, F.; Cheng, X.; Lu, G.; Yin, Y.-C.; Wu, Y.-C.; Pan, R.; Luo, J.-D.; Huang, F.; Feng, L.-Z.; Lu, L.-L.; Ma, T.; Zheng, L.; Jiao, S.; Cao, R.; Liu, Z.-P.; Zhou, H.; Tao, X.; Shang, C.; Yao, H.-B.
- 标题: Amorphous chloride solid electrolytes with high Li-ion conductivity for stable cycling of all-solid-state high-nickel cathodes
- 期刊: Journal of the American Chemical Society
- DOI: 10.1021/jacs.3c10602
- 摘要: Solid electrolytes (SEs) are central components that enable high-performance, all-solid-state lithium batteries (ASSLBs). Amorphous SEs hold great potential for ASSLBs because their grain-boundary-free characteristics facilitate intact solid-solid contact and uniform Li-ion conduction for high-performance cathodes. However, amorphous oxide SEs with limited ionic conductivities and glassy sulfide SEs with narrow electrochemical windows cannot sustain high-nickel cathodes. Herein, we report a class of amorphous Li-Ta-Cl-based chloride SEs possessing high Li-ion conductivity (up to 7.16 mS cm-1) and low Young’s modulus (approximately 3 GPa) to enable excellent Li-ion conduction and intact physical contact among rigid components in ASSLBs. We reveal that the amorphous Li-Ta-Cl matrix is composed of LiCl<inf>4</inf>3-, LiCl<inf>5</inf>4-, LiCl<inf>6</inf>5- polyhedra, and TaCl<inf>6</inf>- octahedra via machine-learning simulation, solid-state 7Li nuclear magnetic resonance, and X-ray absorption analysis. Attractively, our amorphous chloride SEs exhibit excellent compatibility with high-nickel cathodes. We demonstrate that ASSLBs comprising amorphous chloride SEs and high-nickel single-crystal cathodes (LiNi<inf>0.88</inf>Co<inf>0.07</inf>Mn<inf>0.05</inf>O<inf>2</inf>) exhibit ∼99% capacity retention after 800 cycles at ∼3 C under 1 mA h cm-2 and ∼80% capacity retention after 75 cycles at 0.2 C under a high areal capacity of 5 mA h cm-2. Most importantly, a stable operation of up to 9800 cycles with a capacity retention of ∼77% at a high rate of 3.4 C can be achieved in a freezing environment of −10 °C. Our amorphous chloride SEs will pave the way to realize high-performance high-nickel cathodes for high-energy-density ASSLBs. © 2023 American Chemical Society

### RE116
- ZoteroKey: FZX8ICZA
- 相关性等级: A
- 发表年份: 2022
- 作者: Li, F.; Cheng, X.; Lu, L.-L.; Yin, Y.-C.; Luo, J.-D.; Lu, G.; Meng, Y.-F.; Mo, H.; Tian, T.; Yang, J.-T.; Wen, W.; Liu, Z.-P.; Zhang, G.; Shang, C.; Yao, H.-B.
- 标题: Stable all-solid-state lithium metal batteries enabled by machine learning simulation designed halide electrolytes
- 期刊: Nano Letters
- DOI: 10.1021/acs.nanolett.2c00187
- 摘要: Solid electrolytes (SEs) with superionic conductivity and interfacial stability are highly desirable for stable all-solid-state Li-metal batteries (ASSLMBs). Here, we employ neural network potential to simulate materials composed of Li, Zr/Hf, and Cl using stochastic surface walking method and identify two potential unique layered halide SEs, named Li<inf>2</inf>ZrCl<inf>6</inf>and Li<inf>2</inf>HfCl<inf>6</inf>, for stable ASSLMBs. The predicted halide SEs possess high Li+conductivity and outstanding compatibility with Li metal anodes. We synthesize these SEs and demonstrate their superior stability against Li metal anodes with a record performance of 4000 h of steady lithium plating/stripping. We further fabricate the prototype stable ASSLMBs using these halide SEs without any interfacial modifications, showing small internal cathode/SE resistance (19.48 ω cm2), high average Coulombic efficiency (99.48%), good rate capability (63 mAh g-1at 1.5 C), and unprecedented cycling stability (87% capacity retention for 70 cycles at 0.5 C). © 2022 American Chemical Society. All rights reserved.

### RE117
- ZoteroKey: BCK85MKP
- 相关性等级: B
- 发表年份: 2024
- 作者: Li, J.-C.; Tang, J.; Tian, J.; Cheng, C.; Liao, Y.; Hu, B.; Yu, T.; Li, H.; Liu, Z.; Rao, Y.; Deng, Y.; Zhang, L.; Zhang, X.; Guo, S.; Zhou, H.
- 标题: From oxygen redox to sulfur redox: a paradigm for Li-rich layered cathodes
- 期刊: Journal of the American Chemical Society
- DOI: 10.1021/jacs.3c11569
- 摘要: The utilization of anionic redox chemistry provides an opportunity to further improve the energy density of Li-ion batteries, particularly for Li-rich layered oxides. However, oxygen-based hosts still suffer from unfavorable structural rearrangement, including the oxygen release and transition metal (TM)-ion migration, in association with the tenuous framework rooted in the ionicity of the TM-O bonding. An intrinsic solution, by using a sulfur-based host with strong TM-S covalency, is proposed here to buffer the lattice distortion upon the highly activating sulfur redox process, and it achieves howling success in stabilizing the host frameworks. Experimental results demonstrate the prolonged preservation of the layered sulfur lattice, especially the honeycomb superlattice, during the Li+ extraction/insertion process in contrast to the large structural degeneration in Li-rich oxides. Moreover, the Li-rich sulfide cathodes exhibited a negligible overpotential of 0.08 V and a voltage drop of 0.13 mV/cycle, while maintaining a substantial reversible capacity upon cycling. These superior electrochemical performances can be unambiguously ascribed to the much shorter trajectories of sulfur in comparison to those of oxygen revealed by molecular dynamics simulations at a large scale (∼30 nm) and a long time scale (∼300 ps) via high-dimensional neural network potentials during the delithiation process. Our findings highlight the importance of stabilizing host frameworks and establish general guidance for designing Li-rich cathodes with durable anionic redox chemistry. © 2024 American Chemical Society

### RE118
- ZoteroKey: XDJKV9TA
- 相关性等级: D
- 发表年份: 2025
- 作者: Li, R.; Zhao, W.; Fan, Z.; Zhang, M.; Li, J.; Li, R.; Zuo, Z.; Yang, X.
- 标题: Data-driven design of advanced magnesium-battery electrolyte via dynamic solvation models
- 期刊: Energy & Environmental Science
- DOI: 10.1039/d5ee01304f
- 摘要: Artificial intelligence (AI) facilitates electrolyte screening by correlating the complex physicochemical properties of solvent/clusters with battery performance. However, modeling and interpreting the high-dimensional relationships between the dynamic evolution of ion-solvent clusters and their electrochemical performance with machine learning remains challenging by using the traditional static model. In this work, we developed a dynamic solvation model by precisely extracting descriptors of the composition, solvation, and migration stages for solvated ions. Taking rechargeable magnesium batteries (RMBs) as the sample, the model reveals that the optimal anion-coordinated solvation structure for RMBs features ligand coordination numbers (CNs) of 2/3/4 and an atomic CN of 5, enhancing desolvation and solid electrolyte interphase formation. Additionally, the diffusion coefficient, crucial for ionic conductivity, is influenced by dielectric constants and solvent properties. An intelligent screening process based on this model identifies electrolytes that demonstrate a low overpotential and long cycle life in experimental validation, offering new perspectives on designing high-performance batteries using artificial intelligence. © 2025 The Royal Society of Chemistry.

### RE119
- ZoteroKey: FJBWKM65
- 相关性等级: B
- 发表年份: 2022
- 作者: Li, S.; Chen, Z.; Zhang, W.; Li, S.; Pan, F.
- 标题: High-throughput screening of protective layers to stabilize the electrolyte-anode interface in solid-state Li-metal batteries
- 期刊: Nano Energy
- DOI: 10.1016/j.nanoen.2022.107640
- 摘要: Solid-state Li-metal batteries have attracted growing interest over the years as a promising candidate for next-generation energy storage. Yet, the Li metal not only spontaneously reacts with most solid-state electrolytes (SSEs), but also triggers Li dendrite growth in the SSEs at a lower current density than traditional liquid electrolytes. Buffering the electrolyte-anode interface with a protective layer could be a viable solution to this problem. Herein, we search for candidate protective-layer materials from 2316 experimentally known Li-containing compounds using high-throughput first principles calculations. Tiered screening of both stability and electronic structure allows the identification of 5, 28 and 7 materials as suitable for protecting Li<inf>7</inf>La<inf>3</inf>Zr<inf>2</inf>O<inf>12</inf>, Li<inf>3</inf>PS<inf>4</inf> and LiTi<inf>2</inf>(PO<inf>4</inf>)<inf>3</inf>, respectively. We demonstrate that electron transfer from Li metal to SSE is successfully blocked by the protective layer to restrain the dendrite growth. This work enables a significant reduction of search space for materials discoveries in protective layer for solid-state Li-metal batteries. © 2022 Elsevier Ltd

### RE120
- ZoteroKey: D4FS779N
- 相关性等级: D
- 发表年份: 2023
- 作者: Li, Y.; Chen, X.-L.; Wang, W.-S.; Shi, Z.-W.; Zhu, L.-Q.
- 标题: Egg shell membrane based electrolyte gated oxide neuromorphic transistor
- 期刊: Wuli Xuebao/Acta Physica Sinica
- DOI: 10.7498/aps.72.20230411
- 摘要: In recent years, the study of neuromorphic devices has received extensive attention. It is becoming an important branch of the development of artificial intelligence technology. At the same time, natural biomaterials have several priorities, such as biodegradability, good biocompatibility, and non-toxicity, and have important value in novel portable intelligent systems. The egg shell membrane (ESM) is a fiber scaffold composed of highly crosslinked collagen, glycoprotein and cysteine-rich eggshell membrane proteins. It has porous morphology, thermal stability, mechanical strength, etc. Therefore, these protein-based fiber membranes have several potential applications, including nanocatalysts, microbial fuel cells, and adsorption of toxic dyes. This study adopts ESM as electrolyte, exhibiting extremely high proton conductivity of about 6.4×10–3 S/cm and extremely high electric-double-layer (EDL) capacitance of about 2.8 µF/cm2 at room temperature. Thus, it has extremely strong interfacial EDL electrostatic modulation capability. Then, indium tin oxide EDL transistor is fabricated by using a single step masking processing and magnetron sputtering deposition technology. The device exhibits typical n-type output curves and transfer curves at low operating voltage. In addition, transfer curves are scanned twice. It is observed that the curves approach to each other quite well, indicating the good stabilities. Owing to the extremely strong proton gating effects, the device exhibits excellent electrical performances. Specifically, ON/OFF ratio, mobility and sub-threshold swing are estimated to be about 2.5×106, about 3.2 cm2/(V·s), and about 213 mV/dec, respectively. With the unique interfacial EDL modulation activities of ESM, the transistor can mimic some important synaptic plasticity behaviors, such as excitatory postsynaptic current (EPSC) and paired pulse facilitation (PPF). With the increase of pre-synaptic spike amplitude, the EPSC value increases correspondingly. With the increase of pre-synaptic spike frequency, the EPSC grain increases, indicating the potentials in high-pass synaptic filtering. By loading 64 potentiation spikes and 64 depression spikes, multi-level synaptic weight can be updated, demonstrating potentiation activity and depression activity. Again, with the same potentiation spikes and depression spikes, synaptic weight value curves approach to each other quite well, indicating that the present ESM gated oxide neuromorphic transistor has good stability. Then, an artificial neural network is adopted to perform supervised learning with Modified National Institute of Standards and Technology (MNIST) database. For simulation, a two-layer multilayer perceptron (MLP) neural network with 400 input neurons, 100 hidden neurons and 10 output neurons is adopted. The best recognition accuracy is as high as 92.59%. The proposed ESM gated oxide neuromorphic transistors have certain potentials in low-cost biodegradable neuromorphic systems. © 2023 Institute of Physics, Chinese Academy of Sciences. All rights reserved.

### RE121
- ZoteroKey: PAHTCR4T
- 相关性等级: D
- 发表年份: 2024
- 作者: Li, Z.; Hu, Z.; Wang, Y.; Ouyang, R.
- 标题: Molecular dynamics simulation of Co-Fe-based perovskite oxide/water interfaces
- 期刊: Journal of Physical Chemistry C
- DOI: 10.1021/acs.jpcc.4c03394
- 摘要: Perovskite oxides have shown promising catalytic performances in the oxygen evolution reaction (OER), yet the intricate reconstruction at the oxide/electrolyte interfaces has complicated the understanding of the catalytic mechanism and hindered the rational design of catalysts. In this work, molecular dynamics (MD) simulations of perovskite oxide/water interfaces were performed based on on-the-fly machine learning potentials to provide atomistic insights into the influence of solvent on surface structure of the prototypical oxides Ba<inf>0.5</inf>Sr<inf>0.5</inf>Co<inf>0.75</inf>Fe<inf>0.25</inf>O<inf>3</inf> (BSCF) and Rb<inf>0.25</inf>Sr<inf>0.75</inf>Co<inf>0.5</inf>Fe<inf>0.5</inf>O<inf>3</inf> (RSCF). Results show that water plays important roles in many structural phenomena, in particular on transition metal-terminated surfaces. The presence of water facilitates the dynamic oxygen exchange between that in the lattice and that in water via the H-O bonding. Formation of surface peroxo species and gas O<inf>2</inf> molecules was observed, leaving tetragonal [CoO<inf>4</inf>H] surface units in each of which one oxygen is stabilized by forming the O-H bond. In addition, we found that the oxygens bonded to Co atoms are responsible for nearly all of the observed lattice-oxygen-related events due to the weaker bonding of O with Co than with Fe. In comparison to BSCF, no peroxo species and gas O<inf>2</inf> molecules were observed within the same simulation time length on RSCF because of the lower content of Co. These findings highlight the roles of water in surface reconstruction and the importance of Co for the reactivity of lattice oxygen. © 2024 American Chemical Society

### RE122
- ZoteroKey: SQS3XBN3
- 相关性等级: B
- 发表年份: 2025
- 作者: Li, Z.; Huang, J.; Ren, X.; Li, J.; Xiao, R.; Li, H.
- 标题: Mechanistic insights into temperature effects for ionic conductivity in Li6PS5Cl
- 期刊: Journal of Power Sources
- DOI: 10.1016/j.jpowsour.2025.236632
- 摘要: Ensuring solid-state lithium batteries perform well across a wide temperature range is crucial for their practical use. Molecular dynamics (MD) simulations can provide valuable insights into the temperature dependence of the battery materials, however, the high computational cost of ab initio MD poses challenges for simulating ion migration dynamics at low temperatures. To address this issue, accurate machine-learning interatomic potentials are trained, enabling efficient and reliable simulations of the ionic diffusion processes in Li<inf>6</inf>PS<inf>5</inf>Cl over a large temperature range for long-time evolution. Our study reveals the significant impact of subtle lattice parameter variations on Li＋ diffusion at low temperatures and identifies the increasing influence of surface contributions as the temperature decreases. Our findings elucidate the factors influencing low-temperature performance and present strategic guidance towards improving the performance of solid-state lithium batteries under these conditions. © 2025 Elsevier B.V.

### RE123
- ZoteroKey: 5AA9BQ4T
- 相关性等级: A
- 发表年份: 2025
- 作者: Li, Z.; Li, J.; Xie, C.; Butler, K.; Du, F.; Xie, Y.
- 标题: Large-scale simulation unveiled superior potassium-based solid electrolyte with high ionic conductivity and excellent electrochemical stability in M5YSi4 O12 (M=Li, K)
- 期刊: PRX Energy
- DOI: 10.1103/8wkh-238p
- 摘要: Simultaneously achieving interfacial stability and high room-temperature ionic conductivity (≥10-3 S/cm) in solid-state electrolytes is one of the most significant challenges in the development of all-solid-state batteries. In this study, by combining first-principles simulations and large-scale machine-learning molecular dynamics modeling, we demonstrate K5YSi4O12 is such an outstanding electrolyte for K-ion batteries that showcases both intrinsic interfacial stability with metal anode and fast ion diffusivity. Conversely, Li5YSi4O12 only exhibits mediocre performance for Li-ion batteries. Our results show Li5YSi4O12 is thermodynamically unstable and will be reduced by the metal anode, whereas thermodynamically stable K5YSi4O12 presents a wide electrochemical stability window of 0.00-3.27 V versus K/K+, suggesting it is stable in contact with potassium metal. The predicted ionic conductivity is 0.43 and 3.63 mS/cm for Li5YSi4O12 and K5YSi4O12, respectively. Moreover, a significant size effect has been observed in K5YSi4O12, where the accurate ionic conductivity can only be obtained through large-scale simulations. Further analysis reveals low energy barrier and long hopping distance are responsible for the higher ionic conductivity in K5YSi4O12. This work identifies an excellent electrolyte candidate for K-ion batteries and underscores the importance of scale in the modeling of ionic conductivity. © 2025 authors. Published by the American Physical Society. Published by the American Physical Society under the terms of the "https://creativecommons.org/licenses/by/4.0/"Creative Commons Attribution 4.0 International license. Further distribution of this work must maintain attribution to the author(s) and the published article's title, journal citation, and DOI.

### RE124
- ZoteroKey: 5VYNUDG4
- 相关性等级: A
- 发表年份: 2025
- 作者: Li, Z.; Ren, X.; Li, J.; Xiao, R.; Li, H.
- 标题: Gas–solid reaction dynamics on Li6PS5Cl surfaces: a case study of the influence of CO2and CO2/O2Atmospheres using AIMD and MLFF simulations
- 期刊: ACS Applied Energy Materials
- DOI: 10.1021/acsaem.5c01188
- 摘要: In recent years, rapid progress has been made in solid-state lithium batteries. Among various technologies, coating the surface of electrodes or electrolytes has proven to be an effective method to enhance the interfacial stability and improve the battery cycling performance. Recent experimental studies showed that gas–solid reactions offer a convenient approach to forming modified coating layers on the solid electrolyte. Here, we perform computational simulations to investigate this surface reaction process. Specifically, we simulated the gas–solid reactions of Li<inf>6</inf>PS<inf>5</inf>Cl(LPSC) solid-state electrolytes in pure CO<inf>2</inf>and in mixed CO<inf>2</inf>/O<inf>2</inf>atmospheres using ab initio molecular dynamics (AIMD) and machine-learning force fields (MLFF)-accelerated molecular dynamics (MD) approaches. In the former case, LPSC surfaces primarily form Li<inf>2</inf>CO<inf>2</inf>S because it is difficult to dissociate another oxygen atom from the second CO<inf>2</inf>molecule. While in a CO<inf>2</inf>/O<inf>2</inf>mixed atmosphere, the O<inf>2</inf>molecules preferentially adsorb onto the LPSC, which supplies oxygen sites for subsequent CO<inf>2</inf>adsorption to form carbonate −CO<inf>3</inf>units. This reaction pathway ultimately generates an interfacial product dominated by Li<inf>2</inf>CO<inf>3</inf>. These coatings exhibit distinct electronic and ionic conductivity characteristics, allowing the possibility of controlling coating compositions and configurations by adjusting the gas–solid reactions. Key criteria for applying this strategy are extracted from the current research. © 2025 American Chemical Society

### RE125
- ZoteroKey: RB87JVJH
- 相关性等级: D
- 发表年份: 2015
- 作者: Liao, R.; Hu, E.; Yang, L.; Yuan, Y.
- 标题: Space charge behavior in paper insulation induced by copper sulfide in high-voltage direct current power transformers
- 期刊: Energies
- DOI: 10.3390/en8088110
- 摘要: The main insulation system in high-voltage direct current (HVDC) transformer consists of oil-paper insulation. The formation of space charge in insulation paper is crucial for the dielectric strength. Unfortunately, space charge behavior changes because of the corrosive sulfur substance in oil. This paper presents the space charge behavior in insulation paper induced by copper sulfide generated by corrosive sulfur in insulation oil. Thermal aging tests of paper-wrapped copper strip called the pigtail model were conducted at 130 °C in laboratory. Scanning electron microscopy (SEM) was used to observe the surface of copper and paper. Pulse electroacoustic (PEA) and thermally stimulated current (TSC) methods were used to obtain the space charge behavior in paper. Results showed that both maximum and total amount of space charge increased for the insulation paper contaminated by semi-conductor chemical substance copper sulfide. The space charge decay rate of contaminated paper was significantly enhanced after the polarization voltage was removed. The TSC results revealed that copper sulfide increased the trap density and lowered the shallow trap energy levels. These results contributed to charge transportation by de-trapping and trapping processes. This improved charge transportation could be the main reason for the decreased breakdown voltage of paper insulation material. © 2015 by the authors.

### RE126
- ZoteroKey: XPHSTCQ3
- 相关性等级: C
- 发表年份: 2020
- 作者: Lin, Y.-Y.; Yong, A.X.B.; Gustafson, W.J.; Reedy, C.N.; Ertekin, E.; Krogstad, J.A.; Perry, N.H.
- 标题: Toward design of cation transport in solid-state battery electrolytes: structure-dynamics relationships
- 期刊: Current Opinion in Solid State and Materials Science
- DOI: 10.1016/j.cossms.2020.100875
- 摘要: Cation-conducting, solid-state electrolytes represent a burgeoning focus of battery research, offering the potential for enhanced safety profiles, durability, and wide electrochemical stability windows for high energy density. In this review, we focus primarily on the Li/Na ion conductivity as one of the requirements and limiting factors in development of solid-state electrolytes and secondarily on stability. We highlight experimental and computational methods leading to the current state of understanding of solid-state cation transport, with the goal of drawing out structure-property relationships that lead to design strategies. Topics covered include: descriptors and high-throughput search methodologies including machine learning for identification of fast cation conductors; defect chemistry and its relationship to conduction mechanisms including emerging understanding of frustration, disorder, and concerted ion migration; the impact of strain on transport; factors determining stability; and the role of microstructure and extended defects. We conclude certain sections and the overall review with an outlook for the field, offering ideas for necessary research directions to address knowledge and property gaps. © 2020

### RE127
- ZoteroKey: 9MR3RPAG
- 相关性等级: A
- 发表年份: 2019
- 作者: Liu, B.; Yang, J.; Yang, H.; Ye, C.; Mao, Y.; Wang, J.; Shi, S.; Yang, J.; Zhang, W.
- 标题: Rationalizing the interphase stability of lidoped-Li7La3Zr2O12: via automated reaction screening and machine learning
- 期刊: Journal of Materials Chemistry A
- DOI: 10.1039/c9ta06748e
- 摘要: Lithium metal batteries are a promising candidate for future high-energy-density energy storage. However, dendrite growth and the high reactivity of the Li metal anode result in low cycling efficiency and severe safety concerns. Here, we present a strategy to stabilize the lithium metal anode through cation doping in Li<inf>7</inf>La<inf>3</inf>Zr<inf>2</inf>O<inf>12</inf> (LLZOM, M = dopant). High-throughput automated reaction screening together with a machine learning approach are developed to evaluate possible reactions and the thermodynamic stability of the LiLLZOM interfaces under various chemical conditions. It is discovered that some dopants, such as M = Sc3+ (doping on Zr site), Ce3+ (La or Zr), Ac3+ (La), Y3+ (La or Zr), Tm3+ (La or Zr), Er3+ (La or Zr), Ho3+ (La or Zr), Dy3+ (La or Zr), Nd3+ (La or Zr), Tb3+ (La or Zr), Pr3+ (La), Pm3+ (La or Zr), Sm3+ (La or Zr), Gd3+ (La or Zr), Lu3+ (La), Ce4+ (Zr), Th4+ (Zr), and Pa5+ (Zr), exhibit thermodynamic stability against Li; while others, M = Ca2+ (La or Zr), Yb3+ (La), Br3+ (Li), Te4+ (Zr), Se4+ (Zr), S4+ (Zr), Hf4+ (Zr), Cl5+ (Zr), and I5+ (Zr), may lead to the spontaneous formation of a stable, passivating solid electrolyte interphase (SEI) layer on the Li metal, and alleviate dendritic lithium growth. From the machine learning approach, the formation energy of oxides M<inf>x</inf>O<inf>y</inf> emerges as the most crucial feature dominating the route of interface reactions, implying that the M-O bond strength governs the interface stability of the cation-doped LLZOM. The machine learning model then predicts 18 unexplored LLZOM systems, which are all validated in subsequent calculations. Our work offers practical insights for experimentalists into the selection of appropriate dopants in LLZO to stabilize Li metal anodes in solid-state batteries. © 2019 The Royal Society of Chemistry.

### RE128
- ZoteroKey: FAUNRICL
- 相关性等级: B
- 发表年份: 2022
- 作者: Liu, C.; Früchtl, H.; Irvine, J.T.S.; Bühl, M.
- 标题: Computational screening of anode coatings for garnet-type solid-state batteries
- 期刊: Batteries & Supercaps
- DOI: 10.1002/batt.202100357
- 摘要: Making use of a large materials database of DFT-derived structures and energies, we applied a high-throughput computational screening framework to identify lithium-containing oxides as potential anode coatings for lithium (Li) garnet. A preselection of candidate materials was made based on their phase stability, electrochemical stability, and chemical stability, as emerging from this database. Then first-principles calculations (periodic DFT calculations at the PBE level) were performed to further evaluate the Li-ion conductivity and Li wettability of these coatings. A total of 10 Li−M−O compounds (Li<inf>3</inf>BO<inf>3</inf>, LiAlO<inf>2</inf>, Li<inf>5</inf>AlO<inf>4</inf>, Li<inf>4</inf>SiO<inf>4</inf>, Li<inf>8</inf>SiO<inf>6</inf>, Li<inf>4</inf>TiO<inf>4</inf>, Li<inf>8</inf>TiO<inf>6</inf>, Li<inf>6</inf>Zr<inf>2</inf>O<inf>7</inf>, Li<inf>2</inf>HfO<inf>3</inf> and Li<inf>6</inf>Hf<inf>2</inf>O<inf>7</inf>) were identified as the most promising anode coatings. According to our findings, lithium concentration can affect the desired electrochemical stability and Li wettability in an opposing way. Compounds with high Li content tend to have low reduction potential with poor lithium wettability. Target materials may have a “sweet spot” in terms of Li content, where all key properties are balanced in an optimal way. © 2022 The Authors. Batteries & Supercaps published by Wiley-VCH GmbH.

### RE129
- ZoteroKey: RD48DNUV
- 相关性等级: D
- 发表年份: 2016
- 作者: Liu, F.; Zhang, S.-W.; Guo, W.-F.; Wei, Z.-G.; Chen, L.
- 标题: Inference of gene regulatory network based on local bayesian networks
- 期刊: PLOS Computational Biology
- DOI: 10.1371/journal.pcbi.1005024
- 摘要: The inference of gene regulatory networks (GRNs) from expression data can mine the direct regulations among genes and gain deep insights into biological processes at a network level. During past decades, numerous computational approaches have been introduced for inferring the GRNs. However, many of them still suffer from various problems, e.g., Bayesian network (BN) methods cannot handle large-scale networks due to their high computational complexity, while information theory-based methods cannot identify the directions of regulatory interactions and also suffer from false positive/negative problems. To overcome the limitations, in this work we present a novel algorithm, namely local Bayesian network (LBN), to infer GRNs from gene expression data by using the network decomposition strategy and false-positive edge elimination scheme. Specifically, LBN algorithm first uses conditional mutual information (CMI) to construct an initial network or GRN, which is decomposed into a number of local networks or GRNs. Then, BN method is employed to generate a series of local BNs by selecting the k-nearest neighbors of each gene as its candidate regulatory genes, which significantly reduces the exponential search space from all possible GRN structures. Integrating these local BNs forms a tentative network or GRN by performing CMI, which reduces redundant regulations in the GRN and thus alleviates the false positive problem. The final network or GRN can be obtained by iteratively performing CMI and local BN on the tentative network. In the iterative process, the false or redundant regulations are gradually removed. When tested on the benchmark GRN datasets from DREAM challenge as well as the SOS DNA repair network in E.coli, our results suggest that LBN outperforms other state-of-the-art methods (ARACNE, GENIE3 and NARROMI) significantly, with more accurate and robust performance. In particular, the decomposition strategy with local Bayesian networks not only effectively reduce the computational cost of BN due to much smaller sizes of local GRNs, but also identify the directions of the regulations. © 2016 Liu et al.

### RE130
- ZoteroKey: T9WDY75P
- 相关性等级: A
- 发表年份: 2026
- 作者: Liu, W.; Liu, Z.; Lv, S.
- 标题: Thermal monitoring modeling of solid-state batteries: decoding temperature inhomogeneity via machine learning of interfacial heat generation
- 期刊: Applied Energy
- DOI: 10.1016/j.apenergy.2025.127037
- 摘要: Solid-state batteries (SSBs) are promising candidates for next-generation energy storage devices, leveraging lithium metal anodes to achieve higher energy density and enhanced safety. However, nonuniform temperature distributions under high-rate cycling significantly impact the cycle life and rate capability of SSBs, thereby limiting their widespread application. These macroscopic performance variations arise from microstructural heterogeneities at solid–solid interfaces, which induce complex nonlinear pathways leading to thermal inhomogeneity. Consequently, elucidating the mechanisms by which solid–solid interfaces influence thermal behavior and establishing their nonlinear correlations necessitate an integrated characterization and modeling approach. In this work, we present a machine learning-assisted modeling framework that decodes the relationship between interfacial nonlinear heat generation and spatial thermal inhomogeneity in SSBs. Morphological characterizations, including SEM observations, reveal localized structural changes and interfacial cracking in regions of high temperature. Based on these findings, an equivalent circuit model (ECM) guided by electrochemical impedance spectroscopy (EIS) is developed, and a nonlinear heat generation model is constructed using a CNN–LSTM–Transformer architecture. The model accurately captures the spatially resolved, interface-driven nonlinear heat behavior and predicts two-dimensional thermal distributions with high fidelity. The overall prediction accuracy reaches 99.84%, with a maximum deviation below 0.56 °C. This approach provides a numerical foundation for the study of nonlinear interfacial heat generation, allowing quantification of the heat generation rates associated with different solid electrolytes and interface engineering strategies, and supports the development of safer, higher-energy-density solid-state electrolytes and interface designs. © 2025

### RE131
- ZoteroKey: 29U6284B
- 相关性等级: C
- 发表年份: 2025
- 作者: Liu, Y.; Chen, H.; Yao, L.; Ding, J.; Chen, S.; Wang, Z.
- 标题: A physics-guided approach for accurate battery SOH estimation using RCMHCRE and BatteryPINN
- 期刊: Advanced Engineering Informatics
- DOI: 10.1016/j.aei.2025.103211
- 摘要: Accurate monitoring of a battery's state of health (SOH) is crucial for ensuring reliable operation. Data-driven methods for SOH estimation often involve complex feature extraction strategies and models that are difficult to interpret, limiting their generalizability. To overcome these challenges, this paper presents a battery SOH estimation method based on the refined composite multiscale Hilbert cumulative residual entropy algorithm (RCMHCRE) and the battery physical information neural network (BatteryPINN). First, the proposed RCMHCRE algorithm is applied to automatically extract high-quality health features from the battery's voltage and current data, serving as the feature engineering in this study. Second, the network structure of BatteryPINN is developed for SOH prediction, based on the mathematical theory of solid electrolyte interphase (SEI) membrane growth. The proposed strategy enables BatteryPINN to be constrained by the battery aging mechanism during training, thereby ensuring that the network adheres to the underlying physical laws during propagation. To validate the effectiveness of the proposed method, a four-month battery aging experiment is conducted, and a dataset is constructed. Experimental results from three datasets demonstrate that the proposed method offers significant advantages in health feature extraction and SOH estimation compared to other state-of-the-art battery SOH estimation methods, achieving prediction accuracies of less than 1% for both RMSE and MAPE metrics. © 2025 Elsevier Ltd

### RE132
- ZoteroKey: UGJ4UW5R
- 相关性等级: A
- 发表年份: 2024
- 作者: Lomeli, E.G.; Ransom, B.; Ramdas, A.; Jost, D.; Moritz, B.; Sendek, A.D.; Reed, E.J.; Devereaux, T.P.
- 标题: Predicting reactivity and passivation of solid-state battery interfaces
- 期刊: ACS Applied Materials & Interfaces
- DOI: 10.1021/acsami.4c06095
- 摘要: In this work, we build a computationally inexpensive, data-driven model that utilizes atomistic structure information to predict the reactivity of interfaces between any candidate solid-state electrolyte material and a Li metal anode. This model is trained on data from ab initio molecular dynamics (AIMD) simulations of the time evolution of the solid electrolyte-Li metal interfaces for 67 different materials. Predicting the reactivity of solid-state interfaces with ab initio techniques remains an elusive challenge in materials discovery and informatics, and previous work on predicting interfacial compatibility of solid-state Li-ion electrolytes and Li metal anodes has focused mainly on thermodynamic convex hull calculations. Our framework involves training machine learning models on AIMD data, thereby capturing information on both kinetics and thermodynamics, and then leveraging these models to predict the reactivity of thousands of new candidates in the span of seconds, avoiding the need for additional weeks-long AIMD simulations. We identify over 300 new chemically stable and over 780 passivating solid electrolytes that are predicted to be thermodynamically unfavored. Our results indicate many potential solid-state electrolyte candidates have been incorrectly labeled unstable via purely thermodynamic approaches using density functional theory (DFT) energetics, and that the pool of promising, Li-stable solid-state electrolyte materials may be much larger than previously thought from screening efforts. To showcase the value of our approach, we highlight two borate materials that were identified by our model and confirmed by further AIMD calculations to likely be highly conductive and chemically stable with Li: LiB<inf>13</inf>C<inf>2</inf> and LiB<inf>12</inf>PC. © 2024 The Authors. Published by American Chemical Society.

### RE133
- ZoteroKey: SYLGB725
- 相关性等级: C
- 发表年份: 2023
- 作者: Lu, P.; Xia, Y.; Sun, G.; Wu, D.; Wu, S.; Yan, W.; Zhu, X.; Lu, J.; Niu, Q.; Shi, S.; Sha, Z.; Chen, L.; Li, H.; Wu, F.
- 标题: Realizing long-cycling all-solid-state Li-In||TiS2 batteries using Li6+xMxAs1-xS5I (M=Si, Sn) sulfide solid electrolytes
- 期刊: Nature Communications
- DOI: 10.1038/s41467-023-39686-w
- 摘要: Inorganic sulfide solid-state electrolytes, especially Li<inf>6</inf>PS<inf>5</inf>X (X = Cl, Br, I), are considered viable materials for developing all-solid-state batteries because of their high ionic conductivity and low cost. However, this class of solid-state electrolytes suffers from structural and chemical instability in humid air environments and a lack of compatibility with layered oxide positive electrode active materials. To circumvent these issues, here, we propose Li<inf>6+x</inf>M<inf>x</inf>As<inf>1-x</inf>S<inf>5</inf>I (M=Si, Sn) as sulfide solid electrolytes. When the Li<inf>6+x</inf>Si<inf>x</inf>As<inf>1-x</inf>S<inf>5</inf>I (x = 0.8) is tested in combination with a Li-In negative electrode and Ti<inf>2</inf>S-based positive electrode at 30 °C and 30 MPa, the Li-ion lab-scale Swagelok cells demonstrate long cycle life of almost 62500 cycles at 2.44 mA cm−2, decent power performance (up to 24.45 mA cm−2) and areal capacity of 9.26 mAh cm−2 at 0.53 mA cm−2. © 2023, The Author(s).

### RE134
- ZoteroKey: V32RCQYN
- 相关性等级: A
- 发表年份: 2025
- 作者: Lu, Z.; Wu, H.; Gao, Y.; Zhong, Z.
- 标题: Defect regulation of ionic conductivity in Li6PS5Cl based on a large-atom model for solid-state electrolytes
- 期刊: Kuei Suan Jen Hsueh Pao/Journal of the Chinese Ceramic Society
- DOI: 10.14062/j.issn.0454-5648.20250089
- 摘要: Introduction Solid-state electrolytes are critical for advancing lithium-ion battery technologies due to their potential to provide higher safety, improved energy density, and better long-term stability, compared to conventional liquid electrolytes. Among solid-state electrolytes, sulfide-based materials such as Li6PS5Cl (LPSC) are especially promising because of their high ionic conductivity, low interface impedance, and mechanical flexibility. LPSC has an argyrodite structure that inherently offers abundant lithium-ion migration pathways, ensuring efficient ionic transport. However, practical applications of LPSC are often hindered in the presence of intrinsic defects, such as lithium vacancies and LiCl substitutions, thus altering the local atomic environments and macroscopic ionic transport properties. Conventional computational methods like ab initio molecular dynamics (AIMD) offer a quantum-level precision, but are computationally prohibitive in large scales, whereas classical empirical potentials lack the accuracy to capture complex defect-induced local rearrangements. Therefore, developing a computational method that combines quantum accuracy with large-scale simulations remains an important challenge. Methods This study used a deep learning-based large-atom model (DPA-SSE), employing a "pretraining–fine-tuning–distillation" strategy specifically designed for sulfide solid electrolytes. Initially, the model was pretrained based on extensive density functional theory (DFT) data covering diverse sulfide materials and defect structures. Subsequently, it was fine-tuned using a carefully selected subset of 551 high-value DFT configurations specifically related to LPSC and its defect environments, chosen from a larger dataset of 11 631 configurations. These configurations included comprehensive DFT-calculated energies, atomic forces, and virial stress tensors. The fine-tuned model could achieve a quantum-level precision with a significantly reduced mean absolute error in predicting energies and forces. Finally, a distilled model was proposed via leveraging the fine-tuned model to label extensive datasets efficiently, enabling simulations of large-scale systems with thousands to millions of atoms in nanosecond time scales. Results and discussion The molecular dynamics simulations are conducted to systematically investigate the effect of LiCl defect concentration on the ionic conductivity in LPSC at different temperatures by the distilled DPA-SSE model. At a lower temperature (i.e., 333 K), the simulations show that introducing LiCl defects moderately improves the ionic conductivity, compared to pristine LPSC, indicating that defects at a low concentration can create a beneficial local disorder facilitating ion transport. However, at an elevated temperature (i.e., 500 K), the simulations clearly demonstrate a negative correlation between ionic conductivity and increasing defect concentrations. Specifically, the measured ionic conductivities at different defect concentrations (i.e., 0%, 3.8%, and 7.7%) are approximately 3.23 × 10–2, 2.06 × 10–2 S/cm, and 1.36 × 10–2 S/cm, respectively. The reduced ionic conductivity at higher defect concentrations is attributed to an increased structural instability, leading to a partial decomposition or a significant rearrangement of PS4 tetrahedral units, which form critical frameworks for efficient ion migration. The radial distribution function (RDF) analysis further corroborates these findings, showing intensified local coordination and disrupted ion diffusion pathways at higher defect levels. Conclusions This work demonstrated the feasibility and effectiveness of using a deep learning-based large-atom model to accurately and efficiently simulate ionic transport in defect-rich sulfide solid electrolytes. The "pretraining–fine-tuning–distillation" approach significantly reduced the computational cost associated with conventional quantum mechanical simulations, while maintaining a high predictive accuracy. This study provided valuable theoretical insights that could inform the design and optimization of high-performance solid-state electrolytes via revealing the intricate relationship among defect concentrations, local structural dynamics and ionic conductivity. Moreover, the methodological framework presented could have a broad applicability, offering a powerful and scalable computational tool for studying a variety of complex materials in energy storage applications. © 2025 Chinese Ceramic Society. All rights reserved.

### RE135
- ZoteroKey: CH89DVW7
- 相关性等级: C
- 发表年份: 2025
- 作者: Luo, Y.-F.; Chen, G.-J.; Liu, C.-L.; Chung, Y.-T.
- 标题: A neural network-driven method for state of charge estimation using dynamic AC impedance in lithium-ion batteries
- 期刊: Computers, Materials & Continua
- DOI: 10.32604/cmc.2025.061498
- 摘要: As lithium-ion batteries become increasingly prevalent in electric scooters, vehicles, mobile devices, and energy storage systems, accurate estimation of remaining battery capacity is crucial for optimizing system performance and reliability. Unlike traditional methods that rely on static alternating internal resistance (SAIR) measurements in an open-circuit state, this study presents a real-time state of charge (SOC) estimation method combining dynamic alternating internal resistance (DAIR) with artificial neural networks (ANN). The system simultaneously measures electrochemical impedance ∣Z∣ at various frequencies, discharge C-rate, and battery surface temperature during the discharge process, using these parameters for ANN training. The ANN, leveraging its superior nonlinear system modeling capabilities, effectively captures the complex nonlinear relationships between AC impedance and SOC through iterative training. Compared to other machine learning approaches, the proposed ANN features a simpler architecture and lower computational overhead, making it more suitable for integration into battery management system (BMS) microcontrollers. In tests conducted with Samsung batteries using lithium cobalt oxide cathode material, the method achieved an overall average error of merely 0.42% in self-validation, with mean absolute errors (MAE) for individual SOCs not exceeding 1%. Secondary validation demonstrated an overall average error of 1.24%, with MAE for individual SOCs below 2.5%. This integrated DAIR-ANN approach not only provides enhanced estimation accuracy but also simplifies computational requirements, offering a more effective solution for battery management in practical applications. © 2025 The Authors.

### RE136
- ZoteroKey: C626BJKB
- 相关性等级: C
- 发表年份: 2025
- 作者: Lv, Q.; Li, L.-A.; Zhang, X.; Wang, R.; Wen, N.; Xue, L.; Wang, H.; Shen, L.; Chen, D.; Ciucci, F.; Wang, J.
- 标题: Developing dynamic ion transport channels in polymer solid electrolytes for high-performance lithium metal batteries
- 期刊: Journal of the American Chemical Society
- DOI: 10.1021/jacs.5c05911
- 摘要: Solid polymer electrolytes (SPEs) are promising for next-generation solid-state lithium metal batteries owing to their electrochemical stability and high safety. However, limited ionic conductivity and poor interfacial stability have hindered their practical applications. To address these challenges, we propose a novel approach by incorporating trace amounts of sulfone (SL) into polyacrylic-based SPEs, purposely creating “dynamic ion transport channels.” Molecular dynamics simulations and experimental validation demonstrate that the optimal incorporation of SL (in situ-SL2) precisely tunes the solvation structure, establishing dense, multipoint coordination networks via gradient ion–dipole interactions. The inherent flexibility of SL facilitates rapid conformational changes and dynamic bridging with Li+ ions, reducing energy barriers for Li+ elastic hopping and thus enhancing ionic conductivity and lithium-ion transference numbers. Detailed interfacial analysis reveals that in situ SL2 SPE promotes the formation of a stable, inorganic-rich solid electrolyte interphase (SEI), effectively suppressing the metal dendrite growth. The LFP|In situ-SL2|Li cell exhibits over 91.7% capacity retention after 2000 cycles at 3 C, highlighting a superior performance and long-term stability. This work provides valuable insights into designing high-performance SPEs for long-lifetime and safe lithium metal batteries. © 2025 American Chemical Society

### RE137
- ZoteroKey: WE8KYWHC
- 相关性等级: B
- 发表年份: 2025
- 作者: Lv, Y.; Li, J.; Zhang, Z.; Liu, Y.; Yuan, J.; Lin, J.; Wang, X.
- 标题: Mixed ionic-electronic conduit of Ca2+ confined by two-dimensional multicomponent boron-carbon layers
- 期刊: Journal of Physics and Chemistry of Solids
- DOI: 10.1016/j.jpcs.2025.112842
- 摘要: Mixed ionic-electronic conductor (MIEC) materials have widespread applications in fuel cells, all-solid-state battery electrode interface modification materials, and memory devices. Here, we reveal the two-dimensional superionic conduction between graphene-like B–C layers in the Ca–B–C (Ca<inf>2</inf>BC<inf>11</inf>, CaBC<inf>5</inf>, CaB<inf>2</inf>C<inf>4</inf>, and CaB<inf>3</inf>C<inf>3</inf>) compounds. Through molecular dynamics simulations driven by high-precision machine learning potentials, which can be tuned within the range of 900–2100 K with defect concentrations as high as 4.8 %. We discovered that the vacancy mechanism between the hexagonal prism drives its superionic diffusion. The ratio of B and C within the framework can modify the covalent (ICOHP) and ionic (Bader) interactions between the compound and Ca2+, along with the interlayer spacing, thereby significantly influencing the superionic transition temperature. Furthermore, the superionic behavior across multiple phases obviates the need for synthesizing pure-phase materials. With excellent thermal and mechanical stability, these compounds of varying compositions are prospective candidates for high-temperature-resistant electrodes and interface enhancement materials and possess potential applications in many extreme conditions. © 2025 Elsevier Ltd

### RE138
- ZoteroKey: XBUN32UB
- 相关性等级: D
- 发表年份: 2024
- 作者: Ma, C.; Hou, Q.; Liu, C.; Liu, Y.; Duan, Y.; Zhang, C.; Chen, G.
- 标题: Exploring siamese network to estimate sea state bias of synthetic aperture radar altimeter
- 期刊: Frontiers in Marine Science
- DOI: 10.3389/fmars.2024.1432770
- 摘要: Sea state bias (SSB) is a crucial error of satellite radar altimetry over the ocean surface. For operational nonparametric SSB (NPSSB) models, such as two-dimensional (2D) or three-dimensional (3D) NPSSB, the solution process becomes increasingly complex and the construction of their regression functions pose challenges as the dimensionality of relevant variables increases. And most current SSB correction models for altimeters still follow those of traditional nadir radar altimeters, which limits their applicability to Synthetic Aperture Radar altimeters. Therefore, to improve this situation, this study has explored the influence of multi-dimensional SSB models on Synthetic Aperture Radar altimeters. This paper proposes a deep learning-based SSB estimation model called SNSSB, which employs a Siamese network framework, takes various multi-dimensional variables related to sea state as inputs, and uses the difference in sea surface height (SSH) at self-crossover points as the label. Experiments were conducted using Sentinel-6 self-crossover data from 2021 to 2023, and the model is evaluated using three main metrics: the variance of the SSH difference, the explained variance, and the SSH difference variance index (SVDI). The experimental results demonstrate that the proposed SNSSB model can further improve the accuracy of SSB estimation. On a global scale, compared to the traditional NPSSB, the multi-dimensional SNSSB not only decreases the variance of the SSH difference by over 11%, but also improves the explained variance by 5-10 cm2 in mid- and low-latitude regions. And the regional SNSSB also performs well, reducing the variance of the SSH difference by over 10% compared to the NPSSB. Additionally, the SNSSB model improves the computational efficiency by approximately 100 times. The favorable results highlight the potential of the multi-dimensional SNSSB in constructing SSB models, particularly the five-dimensional (5D) SNSSB, representing a breakthrough in overcoming the limitations of traditional NPSSB for constructing high-dimensional models. This study provides a novel approach to exploring the multiple influencing factors of SSB. © © 2024 Ma, Hou, Liu, Liu, Duan, Zhang and Chen.

### RE139
- ZoteroKey: 97IKHFV6
- 相关性等级: A
- 发表年份: 2020
- 作者: Mahbub, R.; Huang, K.; Jensen, Z.; Hood, Z.D.; Rupp, J.L.M.; Olivetti, E.A.
- 标题: Text mining for processing conditions of solid-state battery electrolyte
- 期刊: Electrochemistry Communications
- DOI: 10.1016/j.elecom.2020.106860
- 摘要: The search for safer next-generation lithium ion batteries has motivated development of solid-state electrolytes (SSEs), owing to their wide electrochemical potential window, high ionic conductivity (10−3 to 10−4 S cm−1) and good chemical stability with a wide range of high charge capacity electrode materials. Still, optimization of the processing conditions of SSEs without sacrificing the performance of the complete cell assembly remains challenging. Insights extracted from scientific literature can accelerate the optimization of processing protocols of SSEs, yet digesting the information scattered over thousands of journal articles is tedious and time consuming. In this work, we demonstrate the role of text mining to automatically compile materials synthesis parameters across tens of thousands of scholarly publications using machine learning and natural language processing techniques that glean information into the processing of sulfide and oxide-based Li SSEs. We also gain insight on low temperature synthesis of highly potential oxide-based Li garnet electrolytes, notably Li<inf>7</inf>La<inf>3</inf>Zr<inf>2</inf>O<inf>12</inf> (LLZO), which can reduce the interface complexities during integration of the SSE into cell assembly. This work demonstrates the use of text and data mining to expedite the development of all-solid-state Li metal batteries by guiding hypotheses during experimental design. © 2020 The Authors

### RE140
- ZoteroKey: JSDMFR5P
- 相关性等级: D
- 发表年份: 2012
- 作者: Mahmud, M.; Travalin, D.; Hussain, A.; Girardi, S.; Maschietto, M.; Felderer, F.; Vassanelli, S.
- 标题: Single LFP sorting for high-resolution brain-chip interfacing
- 期刊: 
- DOI: 10.1007/978-3-642-31561-9_37
- 摘要: Understanding cognition has fascinated many neuroscientists and made them put their efforts in deciphering the brain's information processing capabilities for cognition. Rodents perceive the environment through whisking during which tactile information is processed at the barrel columns of the somatosensory cortex (S1). The intra- and trans-columnar microcircuits in the barrel cortex segregate and integrate information during activation of this pathway. Local Field Potentials (LFPs) recorded from these barrel columns provide information about the microcircuits and the shape of the LFPs provide the fingerprint of the underlying neuronal network. Through a contour based sorting method, we could sort neuronal evoked LFPs recorded using high-resolution Electrolyte-Oxide- Semiconductor Field Effect Transistor (EOSFET) based neuronal probes. We also report that the latencies and amplitudes of the individual LFPs' shapes vary among the different clusters generated by the method. The shape specific information of the single LFPs thus can be used in commenting on the underlying neuronal network generating those signals. © 2012 Springer-Verlag.

### RE141
- ZoteroKey: EJBMC494
- 相关性等级: D
- 发表年份: 2009
- 作者: Maina, R.; Tumiatti, V.; Pompili, M.; Bartnikas, R.
- 标题: Corrosive sulfur effects in transformer oils and remedial procedures
- 期刊: 
- DOI: 10.1109/TDEI.2009.5361586
- 摘要: The behavior of corrosive sulfur in mineral oils is examined in terms of the failures observed in transformers, the surfaces of the copper sulfide covered conductors and degraded paper insulating tapes. The role of Dissolved Gas Analysis (DGA) in the evaluation of the risk of copper sulfide formation is described. The degree of corrosiveness of some sulfur compounds is examined and compared using a Kraft paper wrapped-copper test (Standard IEC 62535). The occurrence of DBDS as the most relevant corrosive compound is compared with the presence of other corrosive species in insulating mineral oils. A number of mitigation techniques for corrosive sulfur are described and evaluated. © 2006 IEEE.

### RE142
- ZoteroKey: DERA7HZB
- 相关性等级: B
- 发表年份: 2025
- 作者: Mandal, I.; Mannan, S.; Lu, Y.; Nand Gosvami, N.N.; Wondraczek, L.; Krishnan, N.M.A.
- 标题: Physics-informed machine learning for Na-ion conductivity and activation energy
- 期刊: Journal of Non-Crystalline Solids
- DOI: 10.1016/j.jnoncrysol.2025.123497
- 摘要: Glass-based electrolytes are promising for solid-state batteries due to the absence of grain boundaries. However, filtering the compositional space for suitable glass formulations is challenging due to the extremely wide compositional space of multicomponent glasses. Here, we consider a highly consistent dataset of sodium-ion conductive glasses for developing a physics-informed machine learning model (PIML) of ion conductivity and transport activation energy. The PIML achieves a remarkable 99% goodness of fit for conductivity, outperforming classical ML models. Moreover, it predicts conductivity (σ), activation energy (E<inf>a</inf>), and pre-exponential factor (σ<inf>0</inf>) at various temperatures, even for compositions beyond the training data. Incorporating the Arrhenius equation as a hard constraint enables physically meaningful predictions, especially at varying temperatures. Interpreting the PIML model using Shapley additive explanations (SHAP) highlights oxygen's substantial impact on E<inf>a</inf>. Aside from providing progress in the specific field of glass-based solid electrolytes, these findings highlight the ongoing importance of consistent experimental campaigns for high-quality ML predictions. © 2025 Elsevier B.V.

### RE143
- ZoteroKey: QTV3B79Z
- 相关性等级: D
- 发表年份: 2025
- 作者: Mangilli, A.; Moreau, T.; Maraldi, C.; Alves, M.; Gassot, O.; Egido, A.; Amarouche, L.; Piras, F.; Thibaut, P.; Boy, F.; Picot, N.; Borde, F.
- 标题: Optimal estimation of the geophysical parameters over ocean for the sentinel-6MF reference mission
- 期刊: IEEE Transactions on Geoscience and Remote Sensing
- DOI: 10.1109/TGRS.2025.3625270
- 摘要: Satellite radar altimetry has been used for over 30 years to measure sea surface height (SSH) variations to build records of essential climate variables like the mean sea level (MSL) for a robust assessment of climate change. A key step of the data processing toward this goal is the retracking, that is, the statistical analysis of the radar waveforms to estimate the geophysical parameters. For a robust and optimal estimation, retracking algorithms should account for a reliable waveform model, the time-varying instrumental point target response (PTR), and an accurate description of the waveform noise. However, this is not the case for the operational retracking solutions implemented in the ground segments, which specifically make use of an unweighted estimator, therefore not accounting for the waveform speckle noise. In this article, we present a novel computationally efficient retracking solution for Ku-band low resolution mode (LRM) data that accounts for both the in-flight PTR and a realistic waveform noise through a weighted estimator defined to be statistically equivalent to a maximum likelihood estimator. We consider two waveform models: the Adaptive model and the numerical Brown model, for a consistent comparison with operational retracking solutions. We focus on the current reference mission, Sentinel-6 MF, for which an accurate noise characterization is crucial to account for the pulse-to-pulse correlations resulting from the higher pulse repetition frequency (PRF) compared to conventional configurations. We demonstrate that the novel retracking solution is optimal, providing parameter uncertainties compatible with the Cramér–Rao bounds of minimum variance, and unbiased, while a bias up to 1 cm in the epoch estimation and suboptimality for all parameters is found for the unweighted solutions. We validated the algorithm on realistic simulations and applied it to one cycle of Sentinel-6MF LR 20-Hz data, demonstrating significant improvements in the precision of estimated parameter: ~60% for significant wave height (SWH), ~12% for the epoch, and ~50% for \sigma _{0} compared to current operational solutions. We report for the first time, geophysical parameter uncertainties consistently computed at 20 Hz as output of the retracker. We also introduce an innovative Bayesian approach for analyzing waveform data to complement current solutions, providing a robust method for the estimation of the parameter uncertainties and correlations. Finally, we perform a comprehensive analysis of parameter correlations on simulations and data, compared to theoretical expectations based on Fisher matrix analysis, demonstrating the importance of optimality for a correct estimation. Specifically, we show that the unweighted, suboptimal retracking solution significantly underestimates the epoch-SWH correlation by a factor of ~1.5 in the correlation coefficients, compared to the optimal solution and theoretical expectations. This could significantly impact the estimation of corrections such as sea state bias (SSB) and high-frequency adjustment (HFA), warranting further assessment. Overall, optimal retracking solutions should be considered to derive robust long-term sea-level records for climate research using past, current, and future altimetry missions. © 1980-2012 IEEE.

### RE144
- ZoteroKey: VU5LN8W5
- 相关性等级: D
- 发表年份: 2022
- 作者: Meng, J.; Wang, T.; Zhu, H.; Ji, L.; Bao, W.; Zhou, P.; Chen, L.; Sun, Q.-Q.; Zhang, D.W.
- 标题: Integrated In-sensor computing optoelectronic device for environment-adaptable artificial retina perception application
- 期刊: Nano Letters
- DOI: 10.1021/acs.nanolett.1c03240
- 摘要: With the development and application of artificial intelligence, there is an appeal to the exploitation of various sensors and memories. As the most important perception of human beings, vision occupies more than 80% of all the received information. Inspired by biological eyes, an artificial retina based on 2D Janus MoSSe was fabricated, which could simulate functions of visual perception with electronic/ion and optical comodulation. Furthermore, inspired by human brain, sensing, memory, and neuromorphic computing functions were integrated on one device for multifunctional intelligent electronics, which was beneficial for scalability and high efficiency. Through the formation of faradic electric double layer (EDL) at the metal-oxide/electrolyte interfaces could realize synaptic weight changes. On the basis of the optoelectronic performances, light adaptation of biological eyes, preprocessing, and recognition of handwritten digits were implemented successfully. This work may provide a strategy for the future integrated sensing-memory-processing device for optoelectronic artificial retina perception application. © 2021 American Chemical Society

### RE145
- ZoteroKey: HYCB4ZSH
- 相关性等级: D
- 发表年份: 2018
- 作者: Miao, X.; Miao, H.; Jia, Y.; Guo, Y.
- 标题: Using a stacked-autoencoder neural network model to estimate sea state bias for a radar altimeter
- 期刊: PLOS One
- DOI: 10.1371/journal.pone.0208989
- 摘要: This paper constructed a stacked-autoencoder neural network model (SAE model) to estimate sea state bias (SSB) based on radar altimeter data. Six cycles of the geophysical data record (GDR) from Jason-1/2 radar altimeters were used as a training dataset, and the other 2 cycles of the GDR from Jason-1/2 were used for testing. The inputs to this SAE model include the significant wave height (SWH), wind speed (U), sea surface height (SSH), backscatter coefficient (σ <inf>0</inf> ) and automatic gain control (AGC), and the model outputs the SSB. The model includes one input layer, three hidden layers and one output layer. The SSBs in the GDR of Jason-1/2 were obtained from a nonparametric model based on the SWH and U as input variables; thus, the model has high accuracy but low efficiency. The SSBs in the GDR of HY-2A were computed using a four-parameter parametric model that uses the SWH and U as input variables; therefore, this model’s computational speed is high but its accuracy is low. Thus, we used the HY-2A radar altimeter as an unseen validation dataset to evaluate the performance of the SAE model. Then, we analyzed the contrasting results of these methods, including the differences in the SSB, explained variance, residual error and operational efficiency. The results demonstrate not only that the accuracy of the SAE model is superior to that of the conventional parametric model but also that its operational efficiency is better than that of the nonparametric model. © 2018 Miao et al. This is an open access article distributed under the terms of the Creative Commons Attribution License, which permits unrestricted use, distribution, and reproduction in any medium, provided the original author and source are credited.

### RE146
- ZoteroKey: HASHH23Z
- 相关性等级: C
- 发表年份: 2024
- 作者: Michalak, A.; Behara, S.; Munnangi, M.
- 标题: Reinvestigation of Na5GdSi4O12: a potentially better solid electrolyte than sodium β alumina for solid-state sodium batteries
- 期刊: ACS Applied Materials & Interfaces
- DOI: 10.1021/acsami.3c16153
- 摘要: Developing high-performing solid electrolytes that could replace flammable organic liquid electrolytes is vital in designing safer solid-state batteries. Among the sodium-ion (Na+) conducting solid electrolytes, Na-β″-alumina (BASE) is highly regarded for its employment in solid-state battery applications due to its high ionic conductivity and electrochemical stability. BASE has long been employed in commercial Na-NiCl<inf>2</inf> and Na-S batteries. However, the synthesis of highly conductive BASE is energy-intensive, involving elevated temperatures for sintering and the incorporation of stabilizing additives. Additionally, BASE is highly sensitive to humidity, which limits its applications. Hence, there is an intense search to identify suitable high-performing solid electrolytes that could replace BASE. In this context, we reinvestigated Na<inf>5</inf>GdSi<inf>4</inf>O<inf>12</inf> (NGS) and demonstrated that phase pure NGS could be synthesized by a simple solid-state reaction. Beyond a high ionic conductivity of 1.9 × 10-3 S cm-1 at 30 °C (1.5 × 10-3 S cm-1 for BASE), NGS exhibited high chemical as well as electrochemical stability, lower interfacial resistance, lower deposition and stripping potential, and higher short-circuiting current, designating NGS as a better solid electrolyte than BASE. © 2024 The Authors. Published by American Chemical Society.

### RE147
- ZoteroKey: UGL7DERF
- 相关性等级: C
- 发表年份: 2023
- 作者: Mills, A.; Tsai, W.-Y.; Brahmbhatt, T.; Self, E.C.; Armstrong, B.L.; Hallinan, D.T.; Nanda, J.; Yang, G.
- 标题: Navigating the complexities of solvent and binder selection for solution processing of sulfide solid-state electrolytes
- 期刊: MRS Communications
- DOI: 10.1557/s43579-023-00423-5
- 摘要: We introduce a paradigm of solvent and binder selection for solution-processing Li<inf>6</inf>PS<inf>5</inf>Cl solid-state electrolyte particles based on Hansen solubility parameters. Treatment of the Li<inf>6</inf>PS<inf>5</inf>Cl in selected solvents results in particle morphological change, but crystallographic structure remains intact. Although solution processing reduced the Li<inf>6</inf>PS<inf>5</inf>Cl ionic conductivity, it promotes interfacial stability by alleviating reduction of the solid electrolyte in contact with Li metal. These findings have the potential to enhance the stability, structural integrity, and performance of sulfide solid-state electrolytes in practical applications. Graphical Abstract: [Figure not available: see fulltext.]. © 2023, The Author(s), under exclusive licence to The Materials Research Society.

### RE148
- ZoteroKey: 4WADFQL6
- 相关性等级: D
- 发表年份: 2025
- 作者: More, A.; Ebmeyer, W.; Dholabhai, P.P.
- 标题: Mechanisms for oxygen vacancy defect migration in SrTiO3/NiO heterostructures: effect of interface layer chemistry and misfit dislocation structure
- 期刊: Journal of Applied Physics
- DOI: 10.1063/5.0283278
- 摘要: Perovskite-based oxide heterostructures display promising properties resulting from interface phenomena, making them good candidates for next-generation solid oxide fuel cell electrolytes. Among the different features exhibited by these interfaces, misfit dislocations play an important role in influencing ionic transport, yet their role remains poorly understood, a phenomenon also observed in rock salt-perovskite interfaces. In SrTiO<inf>3</inf>/NiO heterostructures, we investigate oxygen vacancy migration near misfit dislocations using atomistic simulations in conjunction with a high-throughput nudged elastic band-based framework. By comprehensively mapping activation energy barriers across different interfacial chemistries and asymmetric structural features, we explore how the dislocation structure, which is dependent on the local interfacial chemistry, modulates oxygen vacancy migration. This study aims to shed light on the role of dopants, oxygen vacancies, interfacial chemistry, and extended defects in shaping ionic migration at the atomic scale. Misfit dislocations are often considered thermodynamic sinks for oxygen vacancies, oftentimes hindering ionic conductivity at such interfaces. We report dynamic behavior at interfaces that is largely dependent on the local coordination environment, challenging this conventional perspective. The study attempts to bridge the crucial gap in understanding interface-governed ion transport mechanisms in complex oxide heterostructures. © 2025 Author(s).

### RE149
- ZoteroKey: BBXYEVWR
- 相关性等级: A
- 发表年份: 2021
- 作者: Nakayama, K.; Tanibata, N.; Takeda, H.; Kobayashi, R.; Nakayama, M.; Watanabe, N.
- 标题: Molecular dynamics simulation of Li-ion conduction at grain boundaries in NaSiCON-type LiZr2(PO4)3 solid electrolytes
- 期刊: Journal of Physical Chemistry C
- DOI: 10.1021/acs.jpcc.1c07314
- 摘要: Na superionic conductor-type LiZr<inf>2</inf>(PO<inf>4</inf>)<inf>3</inf> (LZP)-related materials are considered promising solid electrolytes that can assist in realizing rechargeable all-solid-state Li-ion batteries with high Li-ion conductivity and electrochemical stability. However, the grain boundary (GB) resistance considerably reduces the total Li-ion conductivity of the sintered polycrystalline body, which is observed in LZP and several other Li-ion conductive oxides. In this regard, the rational design of solid-solid interfaces is known to improve the ionic conductivity. Therefore, examining the ion conduction mechanism at GBs is important from the viewpoints of practical usability and elucidation of the fundamental knowledge on dynamics in crystalline solids. In this study, 32 GB models were constructed, consisting of various Miller indices and terminations, and the corresponding GB Li-ion conductivities were evaluated using molecular dynamics simulations with density functional theory-derived force-field parameters. A few of the GB models exhibited improved Li-ion conductivities compared to the bulk ionic conductivity. Machine learning analysis using descriptors derived from interfacial structure characteristics suggested that the size of cavities around the original Li 6b sites significantly affected the GB ionic conductivity, which could enable the rational design of GB structures. © 2021 The Authors. Published by American Chemical Society

### RE150
- ZoteroKey: 8PZ3F7ZC
- 相关性等级: A
- 发表年份: 2022
- 作者: Nakayama, M.; Nakayama, K.; Harada, M.; Tanibata, N.; Takeda, H.; Noda, Y.; Kobayashi, R.; Karasuyama, M.; Takeuchi, I.; Kotobuki, M.
- 标题: Na superionic conductor-type LiZr2(PO4)3 as a promising solid electrolyte for use in all-solid-state Li metal batteries
- 期刊: Chemical Communications
- DOI: 10.1039/d2cc01526a
- 摘要: All-solid-state Li-ion batteries are of considerable interest as safer alternatives to Li-ion batteries containing flammable organic electrolytes. To date, however, achieving sufficient charging and discharging rates, in addition to capacity, at room temperature using these all-solid-state batteries has been challenging. To overcome these issues, material simulations and informatics investigations of a relatively new Na superionic conductor (NASICON)-type LiZr<inf>2</inf>(PO<inf>4</inf>)<inf>3</inf> (LZP) electrolyte were conducted to elucidate its characteristics and material functions. The following thermodynamic and/or kinetic properties of NASICON-type Li-ion conductive oxides were investigated with respect to the crystal structure mainly using material simulation and informatics approaches: (1) the electrochemical stabilities of LZP materials with respect to Li metal and (2) Li-ion conductivities in the bulk and at the grain boundaries. An efficient materials informatics search method was employed to optimise the material functions of the LZP electrolyte via Bayesian optimisation. This study should promote the application of LZP in all-solid-state batteries for use in technologies such as mobile devices and electric vehicles and enable more complex composition and process control. © 2022 The Royal Society of Chemistry.
