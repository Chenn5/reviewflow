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

### RE201
- ZoteroKey: 6CLVBCY8
- 相关性等级: D
- 发表年份: 2008
- 作者: Sundara Rajan, J.S.; Dwarakanath, K.; Naidu, C.J.; Tripathy, A.K.
- 标题: Monitoring of total and mercapt an sulphur under combined thermal electrical ageing of paper-oil insulation system
- 期刊: 
- DOI: 10.1109/ICDL.2008.4622506
- 摘要: Corrosion of copper conductors due to Sulphur in transformer oil is a serious problem affecting both Power and converter transformers. The reactive and corrosive sulphur components are of very low order in fresh transformer oils but during service, some sulphur components are converted to reactive and corrosive forms which react with copper forming copper sulphide. Copper sulphide migrates from conductor surface to outer layers of paper and from there it is carried to other parts of the transformer. Since copper sulphide is conductive, it affects the voltage distribution leading to surface discharges. The paper insulation is damaged due to these discharges and leads to breakdown of insulation. In this study, samples of paper insulated conductors are subjected to combined thermal/electrical ageing and Total sulphur and Mercaptan sulphur levels of oil are regularly monitored. Mercaptan is also added to oil and then subjected to thermal ageing and measurements are repeated to determine the rate of Mercaptan sulphur consumption in oil. The discharge characteristics of the insulation were also studied after thermal/electrical ageing for establishing correlation between copper corrosion and PD characteristics.

### RE202
- ZoteroKey: URIQF4C5
- 相关性等级: A
- 发表年份: 2025
- 作者: Tai, Y.-T.; Tian, H.-K.
- 标题: Revealing cobalt-induced Li-ion trapping at the LATP/LCO interface with a fine-tuned machine learning interatomic potential
- 期刊: Chemical Communications
- DOI: 10.1039/d5cc03941j
- 摘要: We investigate how Co migration from LiCoO<inf>2</inf> into the solid electrolyte LATP impacts Li-ion transport using fine-tuned machine learning interatomic potentials. Our simulations reveal that Co substitution at Ti sites induces local Li-ion trapping and disrupts long-range diffusion pathways. This study provides atomistic insights into interfacial resistance in all-solid-state batteries and highlights a predictive framework for interface design. © 2025 The Royal Society of Chemistry.

### RE203
- ZoteroKey: YZGB2XTI
- 相关性等级: A
- 发表年份: 2025
- 作者: Tao, K.; He, W.; Chen, A.; Han, Y.; Li, J.
- 标题: Harnessing lateral transfer learning for pioneering solid electrolyte interphase innovation
- 期刊: Energy Storage Materials
- DOI: 10.1016/j.ensm.2025.104034
- 摘要: The rapid growth in energy storage demands, particularly in electric vehicles and portable electronics, has positioned solid-state batteries (SSBs) at the forefront of cutting-edge research. Compared to conventional lithium-ion batteries, SSBs offer significant advantages, including enhanced safety, higher energy density, and extended cycle life. However, a major challenge lies in identifying solid electrolyte interphase (SEI) materials with high shear modulus (G<inf>s</inf>) and exceptional ion transport properties to prevent lithium dendrite formation and improve overall battery performance. Here, we introduce an innovative approach utilizing lateral transfer learning to accelerate the discovery of high-performance SEI materials. Traditional machine learning models often require large datasets, which are typically unavailable for specialized material properties like G<inf>s</inf>. To address this, we applied lateral transfer learning, transferring knowledge from models trained on larger datasets (bandgap data) to predict G<inf>s</inf> within smaller datasets. By leveraging Crystal Graph Convolutional Neural Networks (CGCNN), the method effectively captures structural relationships at the atomic level, achieving a G<inf>s</inf> prediction accuracy of 90 %, ultimately identifying 12 promising SEI candidates. This sophisticated methodology not only accelerates material discovery but also opens new pathways for deploying artificial intelligence in advanced energy materials, driving progress toward safer and more efficient SSBs. © 2025

### RE204
- ZoteroKey: WLFXEH5F
- 相关性等级: B
- 发表年份: 2023
- 作者: Tao, K.; Wang, Z.; Han, Y.; Li, J.
- 标题: Rapid discovery of inorganic-organic solid composite electrolytes by unsupervised learning
- 期刊: Chemical Engineering Journal
- DOI: 10.1016/j.cej.2022.140151
- 摘要: Inorganic-organic solid composite electrolytes (SCEs) have been widely concerned owing to their excellent film forming performance, good wettability and low flammability. However, their high polymer crystallinity leads to the low ionic conductivity (σ), seriously impeding practical applications. Discovering SCEs with high σ through trial-and-error experiments and high-throughput calculations from massive material search space is an impractical task. The severe scarcity of experimental data on known SCEs even limits the utilization of supervised learning. Here, we adopted an unsupervised learning (UL) model to discover new SCEs with high σ based on <50 known experimental data. Our model revealed the key physical factors that affected the σ and clustered most of the known SCEs with high σ into four groups. From that we rapidly identified 49 promising SCEs with high σ, compared them with previous experimental results, and found two structures with the lowest Li+ migration activation energy (only 0.212 eV). This work fully exploited the potential of UL to overcome the limitations of data scarcity in material discovery. Importantly, we shortened the screening period of SCEs by ∼23 years, providing a new idea for the rapid discovery and targeted design of materials for solid-state batteries. © 2022 Elsevier B.V.

### RE205
- ZoteroKey: KRFVMDLP
- 相关性等级: A
- 发表年份: 2025
- 作者: Tawfik, S.A.; Berk, J.; Walsh, T.R.; Rana, S.; Venkatesh, S.
- 标题: Accelerated discovery of solid-state electrolytes using bayesian optimization
- 期刊: Journal of Physical Chemistry C
- DOI: 10.1021/acs.jpcc.5c00954
- 摘要: Current lithium batteries do not fully meet the longevity and safety requirements of electric vehicles. Novel solid-state lithium-ion batteries could be a compelling solution to these problems. In this work, we unravel some of these new materials with potentially high lithium conductivity by using a Bayesian optimization approach. This involves exploring the material space for new solid-state electrolyte materials with the objective of maximizing lithium diffusivity. The materials selected by the Bayesian optimization algorithm are then examined using ab initio molecular dynamics to estimate their diffusion energy barrier. We establish that the materials are electronic insulators, a requirement in electrolyte materials, by computing the electronic bandgaps of each of the selected materials using a hybrid exchange method and then examine the stability of the materials at the lithium metal anode interface by computing the crystal decomposition energies. Out of the selected materials, we find that Li<inf>3</inf>YBr<inf>6</inf> has a reasonably low diffusion barrier, a high bandgap, and is potentially the most stable material at the lithium metal interface. In addition to introducing stable and high-diffusivity solid-state electrolyte materials, our work presents a material discovery method that can be applied to a broad range of applications. © 2025 American Chemical Society.

### RE206
- ZoteroKey: FSYV8J8D
- 相关性等级: A
- 发表年份: 2025
- 作者: Tawfik, S.A.; La, L.; Nguyen, T.M.; Tran, T.; Gupta, S.; Venkatesh, S.
- 标题: Scale matters: simulation of nanoscopic dendrite initiation in lithium solid electrolyte interphases using a machine learning potential
- 期刊: Journal of Materials Chemistry A
- DOI: 10.1039/d4ta08189g
- 摘要: Although lithium solid state electrolytes show promise in mitigating the chemical instabilities of liquid electrolytes in today's mainstream rechargeable batteries, solid state electrolytes still suffer from dendrite formation, which leads to battery degradation and short circuiting. Dendrite initiation and propagation in specific solid state electrolyte materials has been explained, at a microscopic scale, as emerging from the lithium filling of pores within the solid state electrolytes via microcracks. At the atomistic scale, the thermodynamic instability of many solid state electrolyte materials can explain their susceptibility to crystal decomposition upon contact with the lithium anode. However, for a more complete picture of the dendrite formation mechanisms, an understanding of the dendrite initiation mechanism at the intermediate nanoscopic scale is required. This work applies a machine learning potential (DIEP) for simulating six different solid state electrolyte-lithium interfaces at 300 K and 1000 K, with model sizes ranging from 18k to 36k atoms, for durations exceeding 20 ps. Our simulations show that the lithium dendrite initiation process can have an underpinning nanoscopic mechanism, in which the crystal decomposition by direct lithium interaction leads to the clustering of lithium. The simulations also suggest a possible mechanism for the creation of voids within the solid-electrolyte interphase, which have been observed in the Li|Li<inf>6</inf>PS<inf>5</inf>Cl|Li interface. © 2025 The Royal Society of Chemistry.

### RE207
- ZoteroKey: ZQCUG9KJ
- 相关性等级: D
- 发表年份: 2022
- 作者: Terabe, K.; Tsuruoka, T.; Tsuchiya, T.; Hasegawa, T.
- 标题: Ionic nanoarchitectonics for artificial intelligence devices
- 期刊: 
- DOI: 
- 摘要: Ionic devices that operate by ion transport in solids have been studied extensively as energy devices such as all-solid-state batteries and fuel cells, but in recent years, they have also attracted attention as next-generation artificial intelligence devices. By controlling local ion transport near interfaces between electrodes and ionic conductors, interesting properties, which are not available with conventional semiconductor devices, are obtained. We call this method as ionic nanoarchitectonics. Among the nanoionic devices with various properties created by the ionic nanoarchitectonics, atomic switches and artificial intelligence devices such as artificial synapses and decision-making devices are introduced. © Springer Nature Switzerland AG 2022. All rights are reserved.

### RE208
- ZoteroKey: 6PQT2CS2
- 相关性等级: C
- 发表年份: 2025
- 作者: Tian, A.; He, L.; Ding, T.; Dong, K.; Wang, Y.; Jiang, J.
- 标题: A generic physics-informed neural network framework for lithium-ion batteries state of health estimation
- 期刊: Energy
- DOI: 10.1016/j.energy.2025.137215
- 摘要: Accurate, practical, and robust battery state of health (SOH) assessment is crucial for the efficient and reliable operation of electric vehicles. However, reliable and precise battery SOH estimation remains challenging due to the complexity of battery aging models and the difficulty in parameter identification. In this paper, a general physics-informed neural network (PINN) framework is proposed, which uses a two-branch structure to achieve accurate estimation of SOH. Specifically, the degradation model is established by reconstructing the solid electrolyte interphase (SEI) film growth model using Universal Differential Equations (UDE). The extracted features are input into the first multilayer perception (MLP) branch to generate a preliminary SOH estimation. These features, initial SOH and the partial derivative of SOH to features are innovatively input into the degradation model represented by the second MLP branch, and the SEI growth model is explicitly simulated. Finally, the SEI film volume prediction results are mapped back to SOH. An applied voltage window (approximately 71 %–90 % state of charge range) is designed to extract 13 effective health indicators, making the method applicable to different battery types and charge-discharge protocols. Additionally, 83 batteries and 34,696 data samples including five experimental LFP/graphite batteries and three others with datasets are used to validate proposed approach. The mean absolute percentage error (MAPE) is 0.97 % across all test sets. Compared with other network architectures, the proposed PINN framework demonstrates excellent performance in all normal, small samples and transfer tests. © 2025 Elsevier Ltd

### RE209
- ZoteroKey: 2I8CMS73
- 相关性等级: A
- 发表年份: 2025
- 作者: Türk, H.; Tisi, D.; Ceriotti, M.
- 标题: Reconstructions and dynamics of β-lithium thiophosphate surfaces
- 期刊: PRX Energy
- DOI: 10.1103/5hf9-hlj6
- 摘要: Lithium thiophosphate (LPS) is a promising solid electrolyte for next-generation lithium-ion batteries due to its superior energy storage, high ionic conductivity, and low-flammability properties. Despite its potential, the high reactivity of LPS with common contaminants such as atmospheric water, preparation solvents, and electrode materials poses significant challenges for commercialization. The lack of understanding regarding the structure, morphology, and chemical behavior of the surface of LPS slows down the search for solutions to these issues. Here, we utilize a machine-learning interatomic potential to achieve a fundamental atomistic understanding of the mechanical and chemical properties of the β-Li3PS4 surfaces. Employing molecular-dynamics simulations, we identify relevant complexions formed by surface reconstructions, determine their surface energies, and compute the Wulff shape of β-LPS. The most stable complexions exhibit properties distinctly different from the bulk, including amorphization, increased density, decreased conductivity, and large deformation of the structural building blocks. We demonstrate that these surfaces are not static but undergo significant dynamical activity at room temperature, which is clearly identified by an analysis featuring a time-averaged structural descriptor. Finally, we examine the changes of the electronic structure induced by the surface complexions as well as their effect on the reaction enthalpy with water, which provides us with details on changes in surface reactivity and active sites, underlining the importance of investigating surface complexions under realistic conditions. © 2025 authors. Published by the American Physical Society. Published by the American Physical Society under the terms of the "https://creativecommons.org/licenses/by/4.0/"Creative Commons Attribution 4.0 International license. Further distribution of this work must maintain attribution to the author(s) and the published article's title, journal citation, and DOI.

### RE210
- ZoteroKey: LACTN5P7
- 相关性等级: B
- 发表年份: 2021
- 作者: Ueno, K.; Ichikawa, K.; Sato, K.; Sugita, D.; Yotsuhashi, S.; Takeuchi, I.
- 标题: Robust and efficient calculation of activation energy by automated path search and density functional theory
- 期刊: Physical Review Materials
- DOI: 10.1103/PhysRevMaterials.5.033801
- 摘要: Because inorganic solid electrolytes are one of the key components for application to all-solid-state batteries, high-ionic-conductivity materials must be developed. Therefore we propose a method of efficiently evaluating the activation energy of ionic diffusion by calculating a potential-energy surface (PES), searching for the optimal diffusion path by an algorithm developed using dynamic programming (DP), and calculating the corresponding activation energy by the nudged elastic band (NEB) method. Taking β-Li3PS4 as an example, the activation energy of Li-ion diffusion was calculated as 0.43, 0.25, and 0.40 eV in the a-, b-, and c-axis directions, respectively, which is in good agreement with previously reported values. By comprehensively searching for the lowest energy path by PES-DP, the arbitrariness of the path selection can be eliminated, and the activation energy must only be calculated using the NEB method a few times, which greatly reduces the computational cost required for evaluating activation energy and enables the high-throughput screening of solid-state electrolytes. © 2021 American Physical Society.

### RE211
- ZoteroKey: FVMXLDK8
- 相关性等级: B
- 发表年份: 2024
- 作者: Urata, S.; Kayaba, N.
- 标题: Li diffusion in oxygen-chlorine mixed anion borosilicate glasses using a machine-learning simulation
- 期刊: Journal of Chemical Physics
- DOI: 10.1063/5.0222015
- 摘要: Lithium-ion conducting borate glasses are suitable for solid-state batteries as an interfacial material between a crystalline electrolyte and an electrode, thanks to their superior formability. Chlorine has been known to improve the electron conductivity of borate glasses as a secondary anion. To examine the impact of chlorine on lithium dynamics, molecular dynamics (MD) simulations were performed with a machine-learning interatomic potential (MLIP). The accuracy of the MLIP in modeling chlorine-doped lithium borate (LBCl) and borosilicate (LBSCl) glasses was verified by comparing with available experimental data on density, neutron diffraction S(q), and glass transition temperatures (T<inf>g</inf>). While the MLIP-MD simulations underestimated the density when an isobaric-isothermal (NPT) ensemble was used, the glass models relaxed using the NPT ensemble after a melt-quench simulation employing a canonical (NVT) ensemble possessed reasonable density. The LBCl and LBSCl glass models exhibited increased lithium ion diffusion, and the ions were found to travel longer distances with an increase in the chlorine content. According to the structural analyses, it was observed that chlorine ions primarily interacted with lithium ions rather than the network formers. Consequently, lithium ions that interacted with a higher amount of chlorine showed a moderate increase in mobility. In summary, the MLIP demonstrated reasonable accuracy in modeling chlorine-containing borate glasses and enabled the investigation of the effect of chlorine on electron conductivity. In contrast, the first sharp diffraction peaks in S(q) deviated from the experimental diffractions, suggesting that additional efforts are required to accurately model the middle-range structure of the glasses. © 2024 Author(s).

### RE212
- ZoteroKey: KQRQAT36
- 相关性等级: C
- 发表年份: 1996
- 作者: Vogt, M.C.; Shoemaker, E.L.; Turner, T.
- 标题: A trainable cermet gas microsensor technology using cyclic voltammetry and neural networks
- 期刊: Sensors and Actuators, B: Chemical
- DOI: 10.1016/S0925-4005(97)80098-6
- 摘要: Argonne National Laboratory (ANL) has been developing an economical, new type of gas microsensor to evaluate and demonstrate a new gas sensing technology. The device employs neural data processing to decipher the complex information made available by applying cyclic voltammetry to a rugged, miniature cermet (ceramic metallic) sensing device. The device has demonstrated the potential to address many industrial, safety, and environmental applications. The ANL system employs stepped cyclic voltammetry to produce electrical 'signatures' from a cermet sensor sandwich. The sensors are composed of four overlapping screen-printed thick-films built on a ceramic substrate with an incorporated platinum heating element built on the reverse side from the sensor. The first film is a nickel metal oxide layer that provides a reference source of ions for the sensing device. This is followed by a sandwich of two platinum catalytic electrode layers separated by a tungsten-stabilized bismuth oxide solid electrolyte layer. As a cyclic voltage is ramped across the upper and lower catalytic electrodes (through the solid electrolyte), gases react at the three phase gas/solid electrolyte/electrode boundary and cause a change in the measured ionic current flowing through the sensor. This associates a unique current-voltage profile with each gas species exposed to the sensor. This profile is then digitally sampled into a signature and computational neural networks are used to process the signature and train the sensor support electronics to identify and quantify the gas or mixture. The electrocatalytic (EC) multigas microsensor technology is still under development, but exhibits significant potential advantages over many other commercial gas-sensor technologies. The advantages of the EC microsensor approach are: (a) small size - current prototype microsensor is 2 x 3 x 0.1 mm; Supported by palm-sized micro-electronics package; (b) rugged cermet materials, suitable for high-temperature operation (100-500°C); © demonstrated 'flash' forced overheating (>500°C) to vaporize organic contaminants; (d) demonstrated multigas monitoring potential; (e) demonstrated proof-of-concept in detecting low ppm to high percent levels of O<inf>2</inf>, N<inf>2</inf>, CO<inf>2</inf>, CO, CH<inf>4</inf> (and other HCs), and NO; (f) flexible identification and quantification with neural data processing techniques; (g) flexible interfacing with programmable output. The ANL technology produces a 'smart' sensor through the use of a dedicated programmable microcontroller. It demonstrates a viable mechanism for a variety of gas monitoring and process control applications. The trainability of the device in specific environments, coupled with rugged construction materials and a powerful measurement technique, give the device the potential to overcome many of the limitations which have plagued other technologies.

### RE213
- ZoteroKey: LFPR2NIL
- 相关性等级: C
- 发表年份: 2025
- 作者: von Mentlen, J.-M.; Güngör, A.S.; Demuth, T.; Belz, J.; Plodinec, M.; Dutta, P.; Vizintin, A.; Porcar, L.; Volz, K.; Wood, V.; Prehal, C.
- 标题: Unraveling multiphase conversion pathways in lithium-sulfur batteries through cryo transmission electron microscopy and machine learning-assisted operando neutron scattering
- 期刊: ACS Nano
- DOI: 10.1021/acsnano.5c00536
- 摘要: Understanding the complex physicochemical processes in conversion-type batteries requires investigations across multiple length scales. Here, we present a methodological approach to examine Li-S batteries on the nanoscale by combining cryogenic transmission electron microscopy (cryoTEM) with operando small-angle neutron scattering (SANS). CryoTEM revealed discharge products with a biphasic structure consisting of nanocrystalline Li<inf>2</inf>S within an amorphous Li<inf>2</inf>S<inf>x</inf> matrix. Data analysis of complementary operando SANS measurements was accelerated by a convolutional neural network trained to predict scattering curves based on plurigaussian random fields, enabling comprehensive parameter space exploration for model fitting. Our findings are in line with disproportionation-driven deposition of Li<inf>2</inf>S<inf>2</inf> particles that agglomerate and partially reduce to Li<inf>2</inf>S via solid-state conversion. This challenges the conventional view of direct, stepwise electroreduction of polysulfides at the electrode-electrolyte interface. Overall, our multitechnique approach demonstrates the value of combining localized high-resolution imaging with time-resolved operando scattering measurements to understand complex electrochemical conversion pathways in next-generation energy storage systems. © 2025 The Authors. Published by American Chemical Society.

### RE214
- ZoteroKey: VIBUSMA3
- 相关性等级: D
- 发表年份: 2021
- 作者: Voter, A.F.
- 标题: High-throughput screening to identify inhibitors of SSB-protein interactions
- 期刊: Methods in molecular biology
- DOI: 
- 摘要: The bacterial single-stranded DNA-binding protein (SSB) uses an acidic C-terminal tail to interact with over a dozen proteins, acting as a genome maintenance hub. These SSB-protein interactions are essential, as mutations to the C-terminal tail that disrupt these interactions are lethal in Escherichia coli. While the roles of individual SSB-protein interactions have been dissected with mutational studies, small-molecule inhibitors of these interactions could serve as valuable research tools and have potential as novel antimicrobial agents. This chapter describes a high-throughput screening campaign used to identify inhibitors of SSB-protein interactions. A screen targeting the PriA-SSB interface from Klebsiella pneumoniae is presented as an example, but the methods may be adapted to target nearly any SSB interaction. © 2021, Springer Science+Business Media, LLC, part of Springer Nature.

### RE215
- ZoteroKey: IGL92TRE
- 相关性等级: D
- 发表年份: 2013
- 作者: Wan, C.J.; Zhu, L.-Q.; Zhou, J.M.; Shi, Y.; Wan, Q.
- 标题: Memory and learning behaviors mimicked in nanogranular SiO 2-based proton conductor gated oxide-based synaptic transistors
- 期刊: Nanoscale
- DOI: 10.1039/c3nr02987e
- 摘要: In neuroscience, signal processing, memory and learning function are established in the brain by modifying ionic fluxes in neurons and synapses. Emulation of memory and learning behaviors of biological systems by nanoscale ionic/electronic devices is highly desirable for building neuromorphic systems or even artificial neural networks. Here, novel artificial synapses based on junctionless oxide-based protonic/electronic hybrid transistors gated by nanogranular phosphorus-doped SiO<inf>2</inf>-based proton-conducting films are fabricated on glass substrates by a room-temperature process. Short-term memory (STM) and long-term memory (LTM) are mimicked by tuning the pulse gate voltage amplitude. The LTM process in such an artificial synapse is due to the proton-related interfacial electrochemical reaction. Our results are highly desirable for building future neuromorphic systems or even artificial networks via electronic elements. © 2013 The Royal Society of Chemistry.

### RE216
- ZoteroKey: MAGXP2NR
- 相关性等级: A
- 发表年份: 2024
- 作者: Wan, Z.; Chen, X.; Zhou, Z.; Zhong, X.; Luo, X.; Xu, D.
- 标题: Atom substitution of the solid-state electrolyte Li10GeP2S12 for stabilized all-solid-state lithium metal batteries
- 期刊: Journal of Energy Chemistry
- DOI: 10.1016/j.jechem.2023.09.001
- 摘要: Solid-state electrolyte Li<inf>10</inf>GeP<inf>2</inf>S<inf>12</inf> (LGPS) has a high lithium ion conductivity of 12 mS cm−1 at room temperature, but its inferior chemical stability against lithium metal anode impedes its practical application. Among all solutions, Ge atom substitution of the solid-state electrolyte LGPS stands out as the most promising solution to this interface problem. A systematic screening framework for Ge atom substitution including ionic conductivity, thermodynamic stability, electronic and mechanical properties is utilized to solve it. For fast screening, an enhanced model DopNetFC using chemical formulas for the dataset is adopted to predict ionic conductivity. Finally, Li<inf>10</inf>SrP<inf>2</inf>S<inf>12</inf> (LSrPS) is screened out, which has high lithium ion conductivity (12.58 mS cm−1). In addition, an enhanced migration of lithium ion across the LSrPS/Li interface is found. Meanwhile, compared to the LGPS/Li interface, LSrPS/Li interface exhibits a larger Schottky barrier (0.134 eV), smaller electron transfer region (3.103 Å), and enhanced ability to block additional electrons, all of which contribute to the stabilized interface. The applied theoretical atom substitution screening framework with the aid of machine learning can be extended to rapid determination of modified specific material schemes. © 2023 Science Press

### RE217
- ZoteroKey: W38W7UZQ
- 相关性等级: A
- 发表年份: 2020
- 作者: Wang, C.; Aoyagi, K.; Aykol, M.; Mueller, T.
- 标题: Ionic conduction through reaction products at the electrolyte-electrode interface in all-solid-state Li+batteries
- 期刊: ACS Applied Materials & Interfaces
- DOI: 10.1021/acsami.0c17285
- 摘要: All-solid-state lithium-ion batteries have attracted significant research interest for providing high power and energy densities with enhanced operational safety. Despite the discoveries of solid electrolyte materials with superionic conductivities, it remains a challenge to maintain high rate capability in all-solid lithium-ion batteries in long-term operation. The observed rate degradation has been attributed to reactivity and resistance at the electrode-electrolyte interfaces. We examine interfaces formed between eight electrolytes including garnet, LiPON, and Li10GeP2S12 (LGPS) and seven electrode materials including an NCM cathode and a metallic Li anode and identify the most rapid lithium-ion diffusion pathways through metastable arrangements of product phases that may precipitate out at each interface. Our analysis accounts for possible density functional theory (DFT) error, metastability, and finite-temperature effects by statistically sampling thousands of possible phase diagrams for each interface. The lithium-ion conductivities in the product phases at the interface are evaluated using machine-learned interatomic potentials trained on the fly. In nearly all electrode-electrolyte interfaces we evaluate, we predict that lithium-ion conduction in the product phases making up the interphase region becomes the rate-limiting step for battery performance. © 2020 American Chemical Society.

### RE218
- ZoteroKey: DZ9AL83I
- 相关性等级: A
- 发表年份: 2021
- 作者: Wang, C.; Aoyagi, K.; Mueller, T.
- 标题: Computational design of double-layer cathode coatings in all-solid-state batteries
- 期刊: Journal of Materials Chemistry A
- DOI: 10.1039/d1ta04987a
- 摘要: All-solid-state lithium-ion batteries have great potential for improved energy and power density compared to conventional lithium-ion batteries. With extensive research efforts devoted to the development of inorganic superionic conductors, lithium thiophosphates stand out due to their high ionic conductivity and room-temperature processability. However battery rate performance still suffers from increased impedance attributed to the interfacial reactions between thiophosphate electrolyte and oxide electrodes. Stabilizing the interfaces with a protective coating layer has been proposed as a solution to the interfacial problem, but it is rare for a material to simultaneously exhibit fast ionic conductivity and chemical stability at battery interfaces. Here, we propose a double-layer coating design comprising a sulfide-based layer adjacent to the thiophosphate electrolyte accompanied by a layer that is stable against the oxide cathode. Based on a high-throughput thermodynamic stability screen and active learning molecular dynamics simulations, we identify several sulfide + halide couples that potentially outperform the known coating materials in interfacial stability as well as ionic conductivity. Several halides we identify have been recently identified as novel solid electrolyte candidates. We highlight the integration of room-temperature fast ionic conductors Li<inf>5</inf>B<inf>7</inf>S<inf>13</inf>(137 mS cm−1), Li<inf>7</inf>Y<inf>7</inf>Zr<inf>9</inf>S<inf>32</inf>(6.5 mS cm−1), and Li(TiS<inf>2</inf>)<inf>2</inf>(0.0008 mS cm−1) which potentially reduces interfacial reactivity with minor loss of charge transfer rate through the thiophosphate electrolyte. © The Royal Society of Chemistry 2021.

### RE219
- ZoteroKey: LLPQP5B7
- 相关性等级: A
- 发表年份: 2020
- 作者: Wang, C.; Aoyagi, K.; Wisesa, P.; Mueller, T.
- 标题: Lithium ion conduction in cathode coating materials from on-the-fly machine learning
- 期刊: Chemistry of Materials
- DOI: 10.1021/acs.chemmater.9b04663
- 摘要: The performance of solid-state lithium ion batteries can be improved through the use of interfacial coating materials, but computationally identifying materials with sufficiently high lithium-ion conductivity can be challenging. Methods such as ab initio molecular dynamics that work well for superionic conductors can be prohibitively expensive when used on materials that conduct lithium ions less well but are still suitable for use as interfacial coatings. We demonstrate a way to address this problem using machine-learned interatomic potentials models in the form of moment tensor potentials. To prevent the potentials from significantly deviating from density functional theory calculations, we use molecular dynamics simulations coupled with on-the-fly machine learning. This approach increases the efficiency of the calculations by 7 orders of magnitude compared to purely ab initio molecular dynamics, significantly reducing the uncertainty in calculated migration energies and improving agreement with experimentally determined activation energies. Using this approach, we identify two particularly promising materials for use as coatings in batteries as well as several others that are candidates for doping-enhanced ionic conduction. © 2020 American Chemical Society.

### RE220
- ZoteroKey: JH9EKS4A
- 相关性等级: B
- 发表年份: 2024
- 作者: Wang, C.; Jing, Y.; Zhu, D.; Xin, H.L.
- 标题: Atomic origin of chemomechanical failure of layered cathodes in all-solid-state batteries
- 期刊: Journal of the American Chemical Society
- DOI: 10.1021/jacs.4c02198
- 摘要: The ever-increasing demand for safety has thrust all-solid-state batteries (ASSBs) into the forefront of next-generation energy storage technologies. However, the atomic mechanisms underlying the failure of layered cathodes in ASSBs, as opposed to their counterparts in liquid electrolyte-based lithium-ion batteries (LIBs), have remained elusive. Here, leveraging artificial intelligence-enhanced super-resolution electron microscopy, we unravel the atomic origins dictating the chemomechanical degradation of technologically crucial high-Ni layered oxide cathodes in ASSBs. We reveal that the coupling of surface frustration and interlayer-shear-induced phase transformation exacerbates the chemomechanical breakdown of layered cathodes. Surface frustration, a phenomenon previously unobserved in liquid electrolyte-based LIBs, emerges through electrochemical processes involving surface nanocrystallization coupled with rock salt transformation. Simultaneously, delithiation-induced interlayer shear yields the formation of chunky O1 phases and intricate interfaces/transition motifs, distinct from scenarios observed in liquid electrolyte-based LIBs. Bridging the knowledge gap between the failure mechanisms of layered cathodes in solid-state electrolytes and conventional liquid electrolytes, our study provides unprecedented atomic-scale insights into the degradation pathways of layered cathodes in ASSBs. © 2024 American Chemical Society

### RE221
- ZoteroKey: GLJY7ZCC
- 相关性等级: D
- 发表年份: 2025
- 作者: Wang, C.; Wan, Y.; Tang, Y.; Xu, Z.; Yang, H.; Wang, W.; Wu, M.; Lu, Y.; Hu, H.
- 标题: A high-throughput ion siphon neutralizing space charge layer towards high-rate ultrastable zinc anode chemistry
- 期刊: Nano Energy
- DOI: 10.1016/j.nanoen.2025.111513
- 摘要: Space charge layer (SCL) usually aggravates Zn dendrite growth and side reactions, greatly shortening lifespan of Zn anode in aqueous electrolytes, especially under high-rate operation. Traditional interfacial functional layers, despite efficacy in inhibiting dendrites and side reactions, usually cause extra electrochemical polarization due to the failure to neutralize the SCL. Herein, we initiate an electron sponge-based solid electrolyte interphase (SEI) with redox activity to solve this issue. During Zn plating/stripping, this SEI functions as a high-throughput “ion siphon” between bulk electrolyte and anode/electrolyte interface, remarkably neutralizing the negative effect of SCL. In situ Raman spectroscopy, distribution of relaxation times (DRT), and phase-field simulations strongly corroborate the “ion siphon” functionality, which is realized by adding only 2 mM K<inf>6</inf>V<inf>10</inf>O<inf>28</inf>·9 H<inf>2</inf>O (KVO) into ZnSO<inf>4</inf> electrolytes. Consequently, symmetrical Zn cells with redox SEIs displays evidently lowered polarization at high rates and long-term cyclability (over 1200 h at 10 mA cm−2/1 mA h cm−2). Zn-ion hybrid capacitor (ZIHC) assembled with activated carbon (cathode) delivers 2-fold higher capacity than that in ZnSO<inf>4</inf> electrolytes at 10 A g−1, with a 92.4 % retention after 80000 cycles. This work unlocks redox SEI as high-throughput “ion siphon” to neutralize SCL, which could apply to other aqueous metal-based energy-storage systems. © 2025 Elsevier Ltd

### RE222
- ZoteroKey: EJ8ZNS4Q
- 相关性等级: C
- 发表年份: 2025
- 作者: Wang, C.; Wu, C.; Yi, J.; Su, X.; Cao, X.; Zhang, K.
- 标题: Study in a novel lithium-ion semi-solid-state batteries: specific equivalent circuit modeling and improved SOC estimation method
- 期刊: International Journal of Electrochemical Science
- DOI: 10.1016/j.ijoes.2025.101001
- 摘要: Semi-solid-state batteries (SSSBs) combine the high safety and energy density of solid-state batteries with the superior conductivity and longevity of liquid-state batteries. This paper presents a novel SSSB and introduces a targeted modeling and state of charge (SOC) estimation method for its optimization. Initially, by analyzing the internal structure and interfacial properties, the SSSB's advantages over liquid-state and all-solid-state batteries are highlighted. Subsequently, electrochemical impedance spectroscopy and offline parameter identification techniques are employed to construct a specific equivalent circuit model (ECM) that incorporates the unique interfacial properties of the SSSB. This step ensures that the model accurately reflects the battery's behavior under various conditions. Building on this foundation, an improved SOC correction method for end-of-discharge SOC correction is proposed. Based on the SOC estimation results from the extended Kalman filter and the backpropagation neural network (BPNN), a second-layer BPNN is further employed for model training. It trains on discharge data prior to the deviation of EKF's end-of-discharge SOC estimation and corrects the terminal SOC, ensuring cost-effectiveness and timeliness. Finally, experimental validation demonstrates the effectiveness of this method in enhancing the accuracy and robustness of end-of-discharge SOC estimation for the SSSB. This work contributes to the development and application of lithium-ion SSSBs. © 2025 The Authors

### RE223
- ZoteroKey: SCXGULST
- 相关性等级: B
- 发表年份: 2022
- 作者: Wang, F.; Cheng, J.
- 标题: Unraveling the origin of reductive stability of super-concentrated electrolytes from first principles and unsupervised machine learning
- 期刊: Chemical Science
- DOI: 10.1039/d2sc04025e
- 摘要: Developing electrolytes with excellent electrochemical stability is critical for next-generation rechargeable batteries. Super-concentrated electrolytes (SCEs) have attracted great interest due to their high electrochemical performances and stability. Previous studies have revealed changes in solvation structures and shifts in lowest unoccupied molecular orbitals from solvents to anions, promoting the formation of an anion-derived solid-electrolyte-interphase (SEI) in SCE. However, a direct connection at the atomic level to electrochemical properties is still missing, hindering the rational optimization of electrolytes. Herein, we combine ab initio molecular dynamics with the free energy calculation method to compute redox potentials of propylene carbonate electrolytes at a range of LiTFSI concentrations, and moreover employ an unsupervised machine learning model with a local structure descriptor to establish the structure-property relations. Our calculation indicates that the network of TFSI− in SCE not only helps stabilize the added electron and renders the anion more prone to reductive decomposition, but also impedes the solvation of F− and favors LiF precipitation, together leading to effective formation of protective SEI layers. Our work provides new insights into the solvation structures and electrochemistry of concentrated electrolytes which are essential to electrolyte design in batteries. © 2022 The Royal Society of Chemistry.

### RE224
- ZoteroKey: EAMAGT6X
- 相关性等级: A
- 发表年份: 2022
- 作者: Wang, J.; Panchal, A.A.; Sai Gautam, G.; Canepa, P.
- 标题: The resistive nature of decomposing interfaces of solid electrolytes with alkali metal electrodes
- 期刊: Journal of Materials Chemistry A
- DOI: 10.1039/d2ta02202h
- 摘要: A crucial ingredient in lithium (Li) and sodium (Na)-ion batteries (LIBs and NIBs) is the electrolyte. The use of Li metal (Na metal) as the anode in liquid electrolyte LIBs (NIBs) is constrained by several issues including thermal runaway, flammability, electrolyte leakage, and limited chemical stability. Considerable effort has been devoted toward the development of solid electrolytes (SEs) and all-solid-state batteries, which are presumed to mitigate some of the issues of Li metal (Na metal) in contact with flammable liquid electrolytes. However, most SEs, such as Li<inf>3</inf>PS<inf>4</inf>, Li<inf>6</inf>PS<inf>5</inf>Cl and Na<inf>3</inf>PS<inf>4</inf> readily decompose against the highly reducing Li-metal and Na-metal anodes. Using first-principles calculations we elucidate the stability of more than 20 solid‖solid interfaces formed between the decomposition products of Li<inf>3</inf>PS<inf>4</inf>, Li<inf>6</inf>PS<inf>5</inf>Cl (and Na<inf>3</inf>PS<inf>4</inf>) against the Li-metal (Na-metal) electrode. We suggest that the work of adhesion needed to form a heterogenous interface is an important descriptor to quantify the stability of interfaces. Subsequently, we clarify the atomistic origins of the resistance to Li-ion transport at interfaces of the Li-metal anode and selected decomposition products (Li<inf>3</inf>P, Li<inf>2</inf>S and LiCl) of SEs, via a high-fidelity machine learning potential. Utilising an machine learning potential enables nano-second-long molecular dynamics simulations on ‘large’ interface models (here with 8320 atoms), but with similar accuracy to first-principles approaches. Our simulations demonstrate that the interfaces formed between Li metal and argyrodite (e.g., Li<inf>6</inf>PS<inf>5</inf>Cl) decomposition products are resistive to Li-ion transport. The implications of this study are important since binary compounds are commonly found in the vicinity of the Li(Na) metal anode upon chemical and/or electrochemical decomposition of ternary and quaternary SEs. © 2022 The Royal Society of Chemistry.

### RE225
- ZoteroKey: 4795JMZI
- 相关性等级: D
- 发表年份: 2022
- 作者: Wang, N.; Zhang, Y.; Yuan, J.; Hu, L.; Sun, M.; Li, Z.; Yao, X.; Weng, X.; Jia, C.
- 标题: A synergistic strategy of organic molecules introduced a high Zn2+flux solid electrolyte interphase for stable aqueous zinc-ion batteries
- 期刊: ACS Applied Materials & Interfaces
- DOI: 10.1021/acsami.2c12118
- 摘要: Aqueous rechargeable zinc-ion batteries (ARZIBs) are considered as attractive candidates for the next generation of high-safety and low-cost energy storage in large-scale power grids. However, challenges such as the dendrites and the corrosion on the zinc (Zn) surface result in short battery life and low reversibility of Zn plating/stripping. In this work, a method of preconditioning of a zinc anode in hybrid electrolytes (based on poly(ethylene glycol)-200 and H<inf>2</inf>O) to form a solid electrolyte interphase (SEI) that prevents anode corrosion and dendrites is proposed. Though surface composition analysis and density functional theory calculation, this SEI has dense organic and inorganic components due to the induction of organic molecules and anions and has rapid kinetic and high-throughput properties for the transport of zinc ions. As a result, the SEI-modified Zn anode can maintain a low-voltage hysteresis stable cycle for more than 1600 h in aqueous electrolyte. The anode also exhibits impressive reversibility with a high Coulomobic efficiency of 99.23% over 1300 cycles. Furthermore, the ARZIB encapsulated by this anode and Mn-doped V<inf>6</inf>O<inf>13</inf>cathode enables an outstanding electrochemical stability (181.8 mAh g-1after 800 cycles at room temperature, 102.2 mAh g-1after 1000 cycles at -15 °C). This work provides an intriguing idea for the stability maintenance of the anode for ARZIBs or other metal-ion batteries. © 2022 American Chemical Society. All rights reserved.

### RE226
- ZoteroKey: VUHTD3KF
- 相关性等级: C
- 发表年份: 2026
- 作者: Wang, R.; Chen, L.; Xu, J.; Yuan, F.; Han, J.; Li, Z.; Li, Z.; Zhang, Y.; Li, P.; Zhang, L.; Lu, Z.
- 标题: Multimodal deep learning with time-frequency health features for battery SOH and RUL prediction
- 期刊: Journal of Energy Chemistry
- DOI: 10.1016/j.jechem.2025.09.018
- 摘要: This study proposes a multimodal deep learning framework for joint prediction of the state of health (SOH) and remaining useful life (RUL) of lithium-ion batteries. Twelve representative impedance features—covering charge-transfer resistance, solid electrolyte interface (SEI) layer impedance, and ion diffusion—are extracted from electrochemical impedance spectroscopy (EIS) and combined with short voltage/current segments to form a compact, interpretable feature set. A residual multi-layer perceptron (ResMLP) is employed for SOH regression, and a temporal convolutional network with attention (TCN-Attention) is used for RUL estimation. Lifetime experiments on two battery types with different chemistries and form factors, evaluated through three rounds of paired cross-validation, validate the approach. Results show that the proposed features significantly reduce dimensionality and computational cost while substantially lowering SOH error, achieving an average normalized root mean square error of 2.3 %. The RUL prediction reaches an average error of 14.8 %. Overall, the framework balances interpretability, robustness, and feasibility, providing a practical solution for battery management systems (BMS) monitoring and life prediction. © 2025 Science Press

### RE227
- ZoteroKey: 8WFM78ED
- 相关性等级: A
- 发表年份: 2023
- 作者: Wang, Y.; Liu, J.; Du, P.-H.; Sun, Z.; Sun, Q.
- 标题: Screening topological quantum cathode materials for K-ion batteries by graph neural network and first-principles calculations
- 期刊: ACS Applied Energy Materials
- DOI: 10.1021/acsaem.3c00438
- 摘要: Among the key parts of metal-ion batteries, cathode materials significantly affect the energy density and cycling stability. However, due to the large size of K+, not much progress has been made on cathode materials for K-ion batteries (KIBs). In this study, using the Atomistic Line Graph Neural Network and first-principles calculations, for the first time we screen cathode materials for KIBs from 7385 topological quantum materials with high electronic conductivity and reversible capacity. The experimentally synthesized K<inf>2</inf>MnS<inf>2</inf> is discovered to have a reversible capacity of 203.8 mAh/g, an energy density of 564.5 Wh/kg, a small volume change of 6.4%, and multiple channels for K+ transport with fast dynamics. Furthermore, K<inf>2</inf>MnS<inf>2</inf> shows high electrochemical interface stability with the reported solid electrolytes of K<inf>4</inf>V<inf>2</inf>O<inf>7</inf>, and K<inf>3</inf>NbP<inf>2</inf>O<inf>9</inf>. These findings suggest that topological quantum materials expand the design space of battery cathodes. © 2023 American Chemical Society.

### RE228
- ZoteroKey: 26U3J5IC
- 相关性等级: A
- 发表年份: 2025
- 作者: Wang, Y.; Shi, J.; Gao, H.; Wang, M.-S.; Lin, C.
- 标题: Study of void evolution in lithium solid-state batteries: integrating high-throughput phase-field modeling, experimental validation, and machine learning
- 期刊: Advanced Energy Materials
- DOI: 10.1002/aenm.202501616
- 摘要: This study develops a coupled mechanical-electrochemical multiphase-field model to describe the evolution of interface voids during the discharge of solid-state lithium batteries. The model accounts for void collapse induced by the viscoplastic flow of lithium metal under stacking forces and incorporates the microscopic mechanisms of vacancy formation, diffusion, and aggregation, revealing the relationship between vacancy accumulation and void growth. It also accurately captures the effect of stress on vacancy aggregation. Using the Butler-Volmer equation, the study explores the dynamic shrinkage of voids during the electrochemical stripping process at the interface. Based on this model, the synergistic effects of stacking force and external current on void formation and evolution are systematically examined. Additionally, high-throughput phase-field simulations, experimental validation, and machine learning techniques are employed to analyze void growth patterns in different electrolyte materials under varying operating conditions. The results show that in the Li-LLZO system, void growth is primarily influenced by the combined effects of stacking pressure and current density, whereas in the Li-Argyrodite system, stacking pressure plays a more dominant role. These findings deepen the understanding of void evolution in solid-state batteries and provide a quantitative foundation for optimizing battery operation and enhancing interface stability. © 2025 Wiley-VCH GmbH.

### RE229
- ZoteroKey: 7USLQ385
- 相关性等级: C
- 发表年份: 2020
- 作者: Wang, Y.; Sun, X.-R.; Xiao, R.; Chen, L.
- 标题: Computational screening of doping schemes for LiTi2(PO4)3 as cathode coating materials
- 期刊: Chinese Physics B
- DOI: 10.1088/1674-1056/ab7186
- 摘要: In all-solid-state lithium batteries, the impedance at the cathode/electrolyte interface shows close relationship with the cycle performance. Cathode coatings are helpful to reduce the impedance and increase the stability at the interface effectively. LiTi<inf>2</inf>(PO<inf>4</inf>)<inf>3</inf> (LTP), a fast ion conductor with high ionic conductivity approaching 10-3 S⋅cm-1, is adopted as the coating materials in this study. The crystal and electronic structures, as well as the Li+ ion migration properties are evaluated for LTP and its doped derivatives based on density functional theory (DFT) and bond valence (BV) method. Substituting part of Ti sites with element Mn, Fe, or Mg in LTP can improve the electronic conductivity of LTP while does not decrease its high ionic conductivity. In this way, the coating materials with both high ionic conductivities and electronic conductivities can be prepared for all-solid-state lithium batteries to improve the ion and electron transport properties at the interface. © 2020 Chinese Physical Society and IOP Publishing Ltd.

### RE230
- ZoteroKey: IYE3VMIK
- 相关性等级: A
- 发表年份: 2022
- 作者: Wang, Y.; Ye, L.; Chen, X.; Li, X.
- 标题: A two-parameter space to tune solid electrolytes for lithium dendrite constriction
- 期刊: JACS Au
- DOI: 10.1021/jacsau.2c00009
- 摘要: Li dendrite penetration, and associated microcrack propagation, at high current densities is one main challenge to the stable cycling of solid-state batteries. The interfacial decomposition reaction between Li dendrite and a solid electrolyte was recently used to suppress Li dendrite penetration through a novel effect of "dynamic stability". Here we use a two-parameter space to classify electrolytes and propose that the effect may require the electrolyte to occupy a certain region in the space, with the principle of delicately balancing the two property metrics of a sufficient decomposition energy with the Li metal and a low critical mechanical modulus. Furthermore, in our computational prediction prepared using a combination of high-throughput computation and machine learning, we show that the positions of electrolytes in such a space can be controlled by the chemical composition of the electrolyte; the compositions can also be attained by experimental synthesis using core-shell microstructures. The designed electrolytes following this principle further demonstrate stable long cycling from 10 000 to 20 000 cycles at high current densities of 8.6-30 mA/cm2in solid-state batteries, while in contrast the control electrolyte with a nonideal position in the two-parameter space showed a capacity decay that was faster by at least an order of magnitude due to Li dendrite penetration. © 2022 American Chemical Society. All rights reserved.

### RE231
- ZoteroKey: 3CMH7Z6M
- 相关性等级: B
- 发表年份: 2023
- 作者: Wang, Y.; Ye, L.; Fitzhugh, W.; Chen, X.; Li, X.
- 标题: Interface coating design for dynamic voltage stability of solid-state batteries
- 期刊: Advanced Energy Materials
- DOI: 10.1002/aenm.202302288
- 摘要: Intrinsic or interface thermodynamic voltage windows of solid electrolytes are often narrower than the operational voltage range needed by a full battery, thus various interface decomposition reactions can happen in a practical solid-state battery. Experimentally, it is found that a proper battery design utilizing the reactions can lead to a dynamic evolution from interface instability to stability, giving the so-called dynamic voltage stability for advanced battery performance. Here, first the state-of-the-art understanding is articulated about how the dynamic voltage stability should be interpreted in physical picture and treated in computation, emphasizing the potential importance of nonequilibrium reaction pathways. The constrained ensemble computational approach is further applied across most types of solid-state electrolytes to systematically evaluate and compare their dynamic stability voltage windows in response to the mechanical constriction effect. High-throughput calculations are used to search for coating materials for different interfaces between sulfide, halide, and oxide electrolytes and typical cathode materials with enhanced dynamic voltage stability. A comparison with experiment is given to highlight the value of these computational predictions. © 2023 Wiley-VCH GmbH.

### RE232
- ZoteroKey: UW8IIDLD
- 相关性等级: B
- 发表年份: 2025
- 作者: Wang, Z.; Chow, M.-Y.
- 标题: Battery modeling of SEI and metal dendrite growth: a transmission line circuit framework with genetic algorithm-identified parameters
- 期刊: 
- DOI: 10.1109/ICIEA65512.2025.11149030
- 摘要: This paper proposes a transmission line circuit model with two critical incipient faults in lithium-ion batteries. The incipient faults include solid electrolyte interphase growth and metal dendrite growth. Key parameters governing the faults are identified using the genetic algorithm. The analysis of fault parameters reveals how the faults evolve with cycling. Validation results against the public dataset demonstrate the proposed model's capability to estimate the aging voltage with the mean relative error below 0.72%. © 2025 IEEE.

### RE233
- ZoteroKey: A6PV4AUN
- 相关性等级: A
- 发表年份: 2025
- 作者: Wu, J.; Yao, R.; Wang, K.; Sun, Z.; Wang, J.; Wang, Y.; Hu, J.; Xiong, S.
- 标题: Prior-knowledge-driven machine learning modeling for electro-chemo-mechanical failure of solid-state electrolyte
- 期刊: Journal of Energy Chemistry
- DOI: 10.1016/j.jechem.2025.07.039
- 摘要: The electro-chemo-mechanical mechanism is critical for understanding the initiation and propagation of lithium (Li) dendrites in solid-state lithium metal battery (SSLMB). Li dendrites often nucleate within surface defects in the solid-state electrolyte, leading to internal short circuits that hinder practical application of SSLMB. While conventional experimental and finite element methods provide valuable insights, they are often costly, time-consuming, and inefficient for capturing the complicated stress evolution inside solid-state electrolyte. In this study, we propose a novel machine learning strategy that integrates prior knowledge and physics-informed constraints to predict the von Mises stress distribution induced by the internal defects of solid-state electrolyte. High-quality training datasets generated using a multiphysics simulation framework and key findings from previous studies were incorporated as physics-guided constraints to enhance prediction reliability and physical consistency of machine learning models. By employing a modified UNet architecture with squeeze-and-excitation module, it demonstrates remarkably high accuracy in stress prediction and exhibits excellent robustness and generalization across a wide range of defect scenarios. This model allows us to efficiently obtain the electro-chemo-mechanical failure of solid-state electrolyte, thereby guiding microstructural modifications and facilitating the design of SSLMB for practical applications. © 2025 Science Press

### RE234
- ZoteroKey: VAFE328Y
- 相关性等级: B
- 发表年份: 2024
- 作者: Wu, S.; Li, H.
- 标题: Developing a general pretrained multimodal battery model with small parameters based on semantic detection
- 期刊: Energy Storage Science and Technology
- DOI: 10.19799/j.cnki.2095-4239.2024.0092
- 摘要: The advent of ChatGPT signifies the birth of a new scientific research paradigm centered around "pretraining+fine-tuning". Companies such as OpenAI will lead the path toward artificial general intelligence (AGI) models. This indicates that artificial intelligence can surpass human intelligence and solve universal problems. AGI represents a model that is not designed for solving specific problems and even has the ability of self-learning. However, ChatGPT and other models still use texts combined with images as inputs. For a battery system, text information is less and most data as input is multimodal, such as temperature and voltage-current curve. The results related to a battery include the state of the battery including its charge and health, remaining useful life, whether there is a turning point in battery performance diving, and even the assessment of secondary (gradient) use of the battery without previous data. This means that ChatGPT can also help solve the battery system problem; however, its method can involve extra and complex solutions for minor problems even if AGI may solve the current battery problems in the future. Simultaneously, AGI can have huge parameters that are not suitable for offline operation of electric vehicles. We anticipate that AGI for a battery must have its own language and understand the physical and chemical processes during the operation of the battery. If AGI for batteries can understand why batteries become bad for example the lithium dendrites, they should predict all types of battery including all solid state battery. This review discusses how to redesign a battery model, including character representation, data distribution, pretrained methods and strategies, and fine-tuning for various tasks. In addition, minor parameters for the model should be concentrated for offline prediction and under international conditions. We will introduce the stages, problems, and evaluation indexes for developing a pretrained multimodal battery general model with minor parameters based on semantic detection (PBGM). We also present the three-step development strategy in PBGM by the Institute of Physics, Chinese Academy of Sciences (PBGM-IOPCAS). © 2024 Editorial office of Energy Storage Science and Technology. All Rights Reserved.

### RE235
- ZoteroKey: UXABJBR3
- 相关性等级: A
- 发表年份: 2022
- 作者: Wu, W.; Wang, S.; Sun, Q.
- 标题: Topological quantum cathode materials for fast charging Li-ion battery identified by machine learning and first principles calculation
- 期刊: Advanced Theory and Simulations
- DOI: 10.1002/adts.202100350
- 摘要: Fast charging electrode materials require excellent ion conductivity as well as high and stable electrical conductivity. However, the main commercial cathode materials are semiconducting transition metal oxides suffering from low electrical conductivity, so cathode materials with good electrical conductivity are highly desirable. It is well-known that topological quantum materials (TQMs) can exhibit robust electrical conductivity, thus providing a promising solution to this problem. The key question becomes which TQMs can have high ionic conductivity. Herein, such topological quantum cathode materials for fast charging Li-ion battery are identified by using machine learning combined with first-principle calculation, where the supervised regression models are trained for diffusion energy barrier prediction. Among 7385 TQMs, 20 materials are found to have a diffusion energy barrier less than 1.0 eV. Especially, LiMnAs exhibits a reversible capacity of 195.9 mAh g−1, higher than that of commercial cathodes while with comparable diffusion energy barrier. Furthermore, LiMnAs shows high interface stability with selected solid lithium metal oxides electrolytes. This study not only opens a new path to developing novel cathode materials, but also expands the applications of TQMs. © 2021 Wiley-VCH GmbH.

### RE236
- ZoteroKey: HEYBYRIR
- 相关性等级: D
- 发表年份: 2025
- 作者: Wu, Z.; Wang, H.; Zhang, Y.
- 标题: Mechanism-traced diagnosis of lithium inventory loss for lithium-ion batteries using physics-driven machine learning
- 期刊: Energy
- DOI: 10.1016/j.energy.2025.138936
- 摘要: During the use of lithium-ion batteries, the loss of lithium inventory (LLI) is a primary cause of performance degradation. However, identifying the root causes of LLI and quantifying the associated mechanisms remain challenging because of the complexity of the physicochemical processes in batteries. This paper presents a diagnostic framework to trace the fundamental mechanisms of LLI by integrating physics-based modelling and machine learning. A coupled electrochemical degradation model is developed to generate synthetic ageing data covering the entire battery lifetime. Physics-informed features are extracted as battery internal ageing indicators. A Gaussian process regression model is then developed to connect the extracted features and different LLIs caused by solid electrolyte interphase growth, lithium plating, and the loss of active material (LAM) induced by stress. The method is evaluated against experimental data from commercial NMC811/C-Si batteries cycled at different temperatures (10 °C, 25 °C, and 40 °C) and state-of-charge (SOC) profiles (0–100 % and 70–85 %). The estimating errors of the battery mechanism-originated LLIs remain at 2 % in most scenarios. Further analysis of the battery degradation evolution under different cycling conditions reveals that LAM-induced LLI can be alleviated via battery cycling within partial SOC ranges. This physics-driven machine learning method enables accurate mechanism-level diagnosis of LLI in ageing batteries under operational conditions and holds potential for the management of battery life. © 2025 Elsevier Ltd

### RE237
- ZoteroKey: STMZBS5Q
- 相关性等级: D
- 发表年份: 2025
- 作者: Xia, F.; Dong, Q.; Xia, L.; An, Z.; Xia, Z.; Gong, C.
- 标题: Health state estimation of retired batteries based on physical constraints
- 期刊: Engineering Applications of Artificial Intelligence
- DOI: 10.1016/j.engappai.2025.112390
- 摘要: With the growing use of retired lithium-ion batteries, accurately monitoring their health status has become increasingly important. This study proposed a method to estimate the health of retired batteries by embedding their capacity degradation characteristics directly into the loss function of a Bidirectional Long Short-Term Memory (BiLSTM) network, combined with a Physically Informed Neural Network (PINN) model. The model is developed by incorporating the dynamics of the solid electrolyte interface (SEI) membrane, which evolves as the lithium-ion poles of the retired battery move. By combining these dynamics with the governing equations of motion, a partial differential equation (PDE) is derived. This approach integrates physical constraints, data-driven learning, and PDEs into a composite loss function. The proposed method is validated on two different datasets under varying operating temperatures. The results show that the PINN-BiLSTM model achieves a Root Mean Square Percentage Error (RMSPE) of 0.024, representing a 9.67 % improvement over the PINN-LSTM. This adaptive PINN method offers highly accurate health state predictions across temperature variations, thus supporting the sustainable use of retired batteries in secondary applications and helping to mitigate energy scarcity. © 2025

### RE238
- ZoteroKey: IJGQATF3
- 相关性等级: D
- 发表年份: 2024
- 作者: Xia, H.; Zan, L.; Dong, H.; Wei, Y.; Yu, Y.; Shu, J.; Zhang, J.-N.; Shan, C.-X.
- 标题: Work-function effect of Ti3C2/Fe-N-C inducing solid electrolyte interphase evolution for ultra-stable sodium storage
- 期刊: Nano Research
- DOI: 10.1007/s12274-024-6693-3
- 摘要: In the quest to enhance the efficiency of sodium-ion batteries, the dynamics of solid electrolyte interphase (SEI) formation are of paramount importance. The SEI layer’s integrity is integral to the charge–discharge efficiency and the overall longevity of the battery. Herein, a novel two-dimensional Ti<inf>3</inf>C<inf>2</inf> fragments enmeshed on iron-nitrogen-carbon (Fe-N-C) nanosheets (Ti<inf>3</inf>C<inf>2</inf>/Fe-N-C) has been synthesized. This electrode features a matrix which has been shown to expedite SEI layer formation through the facilitation of selective anion adsorption, thus augmenting battery performance. Density functional theory calculation reveals that the SEI evolution energy of NaPF<inf>6</inf> at the Ti<inf>3</inf>C<inf>2</inf>/Fe-N-C interface is 0.81 eV, significantly lower than the Ti<inf>3</inf>C<inf>2</inf> (1.23 eV). This process is driven by the electron transportation from Ti<inf>3</inf>C<inf>2</inf> to Fe-N-C substrate, facilitated by their work-function difference, leading to the formation of ferromagnetic Fe species, which possesses Fe 3d d<inf>xz</inf>d<inf>yz</inf>d<inf>z<inf>2</inf></inf> orbitals and undergoes hybridization with the π and σ orbitals of NaF, creating a key intermediate during charging. This process diminishes the antibonding energy and attenuates the orbital interaction with NaF, thus reducing the activation energy and improving the SEI formation reaction kinetics. Consequently, it leads to the creation of multi-interface SEI characterized by high-throughput ion transport and an efficient reaction network. © Tsinghua University Press 2024.

### RE239
- ZoteroKey: BBJ9MWLG
- 相关性等级: B
- 发表年份: 2025
- 作者: Xiao, B.; Zhang, X.; Xu, L.; Wu, X.; Li, J.; Chen, Z.
- 标题: Identifying novel lithium superionic conductors using a high-throughput screening model based on structural parameters
- 期刊: Advanced Functional Materials
- DOI: 10.1002/adfm.202507834
- 摘要: As the key component in solid-state batteries, Li superionic conductors ought to exhibit high ionic conductivities (>10−4 S cm−1) at room temperature (σ<inf>RT</inf>). However, identifying such materials is a grand challenge due to the limited number of known candidates and the difficulty of predicting σ<inf>RT</inf> with both efficiency and accuracy. Herein, a high-throughput screening model is developed that requires only two easily accessible parameters: the diameter of Li-ion diffusion path (D<inf>path</inf>) and the dimension of Li-ion network (D<inf>Li</inf>). This model successfully identifies Li superionic conductors from 132 experimentally available Li-ion conductors. Using this approach, 13 new candidates are screened out of the 21 686 Li-containing materials from the Materials Project, and their Li superionic conductivity is confirmed by first-principle molecular dynamics simulations. Notably, two N-containing materials (i.e., Li<inf>6.5</inf>Ta<inf>0.5</inf>W<inf>0.5</inf>N<inf>4</inf> and Li<inf>6.5</inf>Nb<inf>0.5</inf>W<inf>0.5</inf>N<inf>4</inf>) are identified, enriching the rare N-based Li superionic conductor family, while Li<inf>2</inf>Mo<inf>3</inf>S<inf>4</inf> achieves the highest conductivity of 6.24 × 10−2 S cm−1 due to its unique structure of interconnected Mo<inf>6</inf>O<inf>8</inf> clusters, providing a robust and optimal diffusion path. Li<inf>6.5</inf>Ta<inf>0.5</inf>W<inf>0.5</inf>N<inf>4</inf>, Li<inf>6.5</inf>Nb<inf>0.5</inf>W<inf>0.5</inf>N<inf>4</inf>, and Li<inf>7</inf>PSe<inf>6</inf> have been identified as promising solid-state electrolytes for use at the anode interface for the solid-state Li-ion batteries, while Li<inf>10</inf>X(PS<inf>6</inf>)<inf>2</inf> (X = Si, Ge, or Sn), Li<inf>2</inf>Mn<inf>0.75</inf>Ta<inf>0.5</inf>Sn<inf>0.5</inf>S<inf>4</inf>, and Li<inf>2</inf>Zn<inf>0.5</inf>TaS<inf>4</inf> are suitable for the cathode interface. This work not only proposes a highly effective and accurate screening model for exploring Li superionic conductors but also provides several new frameworks for designing systems with ultrahigh σ<inf>RT</inf> values. © 2025 Wiley-VCH GmbH.

### RE240
- ZoteroKey: 3UA8VJ94
- 相关性等级: B
- 发表年份: 2019
- 作者: Xiao, Y.; Miara, L.J.; Wang, Y.; Ceder, G.
- 标题: Computational screening of cathode coatings for solid-state batteries
- 期刊: Joule
- DOI: 10.1016/j.joule.2019.02.006
- 摘要: Solid-state batteries are on the roadmap for commercialization as the next generation of batteries because of their potential for improved safety, power density, and energy density compared with conventional Li-ion batteries. However, the interfacial reactivity and resulting resistance between the cathode and solid-state electrolyte (SSE) lead to deterioration of cell performance. Although reduction of the cathode/SSE interfacial impedance can be achieved using cathode coatings, optimizing their compositions remains a challenge. In this work, we employ a computational framework to evaluate and screen Li-containing materials as cathode coatings, focusing on their phase stability, electrochemical and chemical stability, and ionic conductivity. From this tiered screening, polyanionic oxide coatings were identified as exhibiting optimal properties, with LiH<inf>2</inf>PO<inf>4</inf>, LiTi<inf>2</inf>(PO<inf>4</inf>)<inf>3</inf>, and LiPO<inf>3</inf> being particularly appealing candidates. Some lithium borates exhibiting excellent (electro)chemical stability at various interfaces are also highlighted. These results highlight the promise of using optimized polyanionic materials as cathode coatings for solid-state batteries. The flammability of organic liquid electrolytes in Li-ion batteries is a serious safety risk. Solid-state batteries (SSBs) replace the liquid with an inorganic solid, dramatically improving the safety. Unfortunately, solid-solid contacts at the cathode/electrolyte interface are often unstable, leading to high interfacial impedance that grows during operation. Buffering this interface with another layer effectively improves stability; however, optimized buffer materials have not been found by previous research. This work develops and uses a computational framework to screen a wide range of chemistries for use as buffer layers between oxide cathodes and sulfide solid electrolytes and identifies the key factors such as Li content and oxygen bonding covalency that affect the stability of these materials. Many of these materials are polyanionic oxides that substantially outperform conventional oxide buffers. Our work provides guidance for material selection for the next-generation SSBs. Solid-state batteries are considered the next generation of batteries, but they still suffer from high interfacial resistance. One strategy to mitigate the problem is to use coating. We performed a computational screening to find promising cathode coating compositions. Polyanionic oxides are highlighted for good overall characteristics, and LiH<inf>2</inf>PO<inf>4</inf>, LiTi<inf>2</inf>(PO<inf>4</inf>)<inf>3</inf>, and LiPO<inf>3</inf> are particularly appealing candidates. Furthermore, factors including oxygen bond covalency and Li content are identified to affect oxidation stability of polyanionic oxide coatings. © 2019

### RE241
- ZoteroKey: 9LLCQIAB
- 相关性等级: B
- 发表年份: 2021
- 作者: Xie, X.-W.; Spotte-Smith, E.W.; Wen, M.; Patel, H.D.; Blau, S.M.; Persson, K.A.
- 标题: Data-driven prediction of formation mechanisms of lithium ethylene monocarbonate with an automated reaction network
- 期刊: Journal of the American Chemical Society
- DOI: 10.1021/jacs.1c05807
- 摘要: Interfacial reactions are notoriously difficult to characterize, and robust prediction of the chemical evolution and associated functionality of the resulting surface film is one of the grand challenges of materials chemistry. The solid-electrolyte interphase (SEI), critical to Li-ion batteries (LIBs), exemplifies such a surface film, and despite decades of work, considerable controversy remains regarding the major components of the SEI as well as their formation mechanisms. Here we use a reaction network to investigate whether lithium ethylene monocarbonate (LEMC) or lithium ethylene dicarbonate (LEDC) is the major organic component of the LIB SEI. Our data-driven, automated methodology is based on a systematic generation of relevant species using a general fragmentation/recombination procedure which provides the basis for a vast thermodynamic reaction landscape, calculated with density functional theory. The shortest pathfinding algorithms are employed to explore the reaction landscape and obtain previously proposed formation mechanisms of LEMC as well as several new reaction pathways and intermediates. For example, we identify two novel LEMC formation mechanisms: one which involves LiH generation and another that involves breaking the (CH2)O-C(O)OLi bond in LEDC. Most importantly, we find that all identified paths, which are also kinetically favorable under the explored conditions, require water as a reactant. This condition severely limits the amount of LEMC that can form, as compared with LEDC, a conclusion that has direct impact on the SEI formation in Li-ion energy storage systems. Finally, the data-driven framework presented here is generally applicable to any electrochemical system and expected to improve our understanding of surface passivation. © 2021 American Chemical Society. All rights reserved.

### RE242
- ZoteroKey: EZ6AFR8U
- 相关性等级: A
- 发表年份: 2025
- 作者: Xie, Y.; Yang, J.; Cao, Y.; Lv, W.; He, Y.-B.; Jiang, L.; Hou, T.
- 标题: InterOptimus: an AI-assisted robust workflow for screening ground-state heterogeneous interface structures in lithium batteries
- 期刊: Journal of Energy Chemistry
- DOI: 10.1016/j.jechem.2025.03.007
- 摘要: The formation of interphase layers, including the cathode-electrolyte interphase (CEI) and solid-electrolyte interphase (SEI), exhibits significant chemical complexity and plays a pivotal role in determining the performance of lithium batteries. Despite considerable advances in simulating the bulk phase properties of battery materials, the understanding of interfaces, including crystalline interfaces that represent the simplest case, remains limited. This is primarily due to challenges in performing ground-state searches for interface microstructures and the high computational costs associated with first-principles methods. Herein, we introduce InterOptimus, an automated workflow designed to efficiently search for ground-state heterogeneous interfaces. InterOptimus incorporates a rigorous, symmetry-aware equivalence analysis for lattice matching and termination scanning. Additionally, it introduces stereographic projection as an intuitive and comprehensive framework for visualizing and classifying interface structures. By integrating universal machine learning interatomic potentials (MLIPs), InterOptimus enables rapid predictions of interface energy and stability, significantly reducing the necessary computational cost in density functional theory (DFT) by over 90%. We benchmarked several MLIPs at three critical lithium battery interfaces, Li<inf>2</inf>S|Ni<inf>3</inf>S<inf>2</inf>, LiF|NCM, and Li<inf>3</inf>PS<inf>4</inf>|Li, and demonstrated that the MLIPs achieve accuracy comparable to DFT in modeling potential energy surfaces and ranking interface stabilities. Thus, InterOptimus facilitates the efficient determination of ground-state heterogeneous interface structures and subsequent studies of structure-property relationships, accelerating the interface engineering of novel battery materials. © 2025 Science Press

### RE243
- ZoteroKey: 532XL8YJ
- 相关性等级: A
- 发表年份: 2025
- 作者: Xiong, Y.; Lin, Z.; Li, J.; Li, Z.; Cheng, A.; Zhang, X.
- 标题: Design of low-resistance composite electrolytes for solid-state batteries based on machine learning
- 期刊: Acta Mechanica Solida Sinica
- DOI: 10.1007/s10338-024-00571-8
- 摘要: Determining the optimal ceramic content of the ceramics-in-polymer composite electrolytes and the appropriate stack pressure can effectively improve the interfacial contact of solid-state batteries (SSBs). Based on the contact mechanics model and constructed by the conjugate gradient method, continuous convolution, and fast Fourier transform, this paper analyzes and compares the interfacial contact responses involving the polymers commonly used in SSBs, which provides the original training data for machine learning. A support vector regression model is established to predict the relationship between the content of ceramics and the interfacial resistance. The Bayesian optimization and K-fold cross-validation are introduced to find the optimal combination of hyperparameters, which accelerates the training process and improves the model’s accuracy. We found the relationship between the content of ceramics, the stack pressure, and the interfacial resistance. The results can be taken as a reference for the design of the low-resistance composite electrolytes for solid-state batteries. © The Chinese Society of Theoretical and Applied Mechanics 2025.

### RE244
- ZoteroKey: VP6TDEKC
- 相关性等级: A
- 发表年份: 2024
- 作者: Xu, J.; Wang, Y.; Fu, X.; Yang, Q.; Lian, J.; Wang, L.; Xiao, R.
- 标题: Discovery of new battery materials based on a big data approach
- 期刊: Energy Storage Science and Technology
- DOI: 10.19799/j.cnki.2095-4239.2024.0565
- 摘要: Solid-state batteries are one of the most promising next-generation energy storage technologies. Designing new battery materials with excellent comprehensive performance is expected to improve the performance of batteries. This article focuses on key scientific issues in solid-state batteries, such as migrated ion transport behavior, complex surface/interface phenomena, and microstructural dynamic evolution. Furthermore, it proposes a high-throughput material screening strategy based on multiprecision transmission. It also discusses the outstanding role of machine learning techniques in accelerating the simulation of complex physical and chemical processes and analyzing the structure-properties relationships of batteries. Benefiting from the application of multiprecision transmission concepts and machine learning techniques, the efficient acquisition of fast ion conductor materials can be achieved from various perspectives, such as direct screening, element substitution, crystal structure construction, and the design of amorphous structures. This allows for a multidimensional analysis of ionic transport performance and microscopic mechanisms, greatly enriching the range of candidate materials for electrode and solid-state electrolyte materials. In addition, the cloud toolkit designed for the development process of battery materials provides multiple features, such as data archiving, analysis, and reutilization, aimed at automating the material development process. The research paradigm and models based on big data introduced in this article, together with emerging machine learning technologies, can effectively accelerate the design and development process of new battery materials, deepen the understanding of complex physical and chemical phenomena inside batteries, and promote the design of practical new solid-state battery materials. © 2024 Editorial office of Energy Storage Science and Technology. All rights reserved.

### RE245
- ZoteroKey: TFMPLXGP
- 相关性等级: B
- 发表年份: 2015
- 作者: Yada, C.; Lee, C.E.; Laughman, D.; Hannah, L.; Iba, H.; Hayden, B.E.
- 标题: A high-throughput approach developing lithium-niobium-tantalum oxides as electrolyte/cathode interlayers for high-voltage all-solid-state lithium batteries
- 期刊: Journal of the Electrochemical Society
- DOI: 10.1149/2.0661504jes
- 摘要: The ever-increasing interest in sustainable mobility is driving the development of innovative batteries with increased energy densities relative to currently commercialized lithium-ion batteries. All-solid-state batteries using 5 V-class positive electrodes are one of those batteries due to their larger volumetric energy density and their superior durability. However, their power density tends to be limited by the large charge transfer resistance at their electrolyte/5 V-electrode interfaces; one explanation for this is the development of significant Li+ deficient layers at the interface. Here we propose a new interlayer material that would effectively resolve the Li+ deficient layers. The partially-crystallized Li<inf>56</inf>Nb<inf>22</inf>Ta<inf>22</inf> oxide was identified using the molecular beam epitaxy (MBE) based high-throughput physical vapor deposition (HT-PVD) approach. Its higher ionic conductivity of 4.2 μS cm-1 and higher permittivity of 165 when measured at 254 kHz, relative to those of conventional LiNbO<inf>3</inf> interlayer (1.8 μS cm-1 and 95, respectively) will be effective for fast charge transfer reactions at the electrolyte/cathode interfaces in 5 V-class all-solid-state batteries. © The Author(s) 2015.

### RE246
- ZoteroKey: SQN2LPVK
- 相关性等级: C
- 发表年份: 2025
- 作者: Yang, B.; Chen, N.; Tian, J.; Sun, L.; Deng, C.; Shang, Y.; Liu, Z.; Wu, N.; Zhao, L.; Wu, F.; Xia, D.; Chen, R.
- 标题: Hopping-phase ion bridge enables fast Li+ transport in functional garnet-type solid-state battery at room temperature
- 期刊: Advanced Materials
- DOI: 10.1002/adma.202415966
- 摘要: Composite polymer electrolytes (CPEs) containing Li<inf>6.4</inf>La<inf>3</inf>Zr<inf>1.4</inf>Ta<inf>0.6</inf>O<inf>12</inf> (LLZTO) is widely regarded as leading candidate for high energy density solid-state lithium-metal batteries due to its exceptional ionic conductivity and environmental stability. However, Li<inf>2</inf>CO<inf>3</inf> and LiOH layers at LLZTO surface greatly hinder Li+ transport between LLZTO-polymer and the electrode–electrolyte interface. Herein, the surface of LLZTO is boronized to obtain functionalized LLZTO, and its conversion mechanism is clarified. By dissolving the crystal structure of cellulose to obtain hopping-phase ion bridge (HPIB), which release the Li+ transport activity of its oxygen-containing polar functional group (─OH, ─O─). Therefore, a high-throughput ion transporter (HTIT-37) with high ion transfer number (0.86) is prepared by introducing the HPIB into functionalized LLZTO and polyvinylidene fluoride interface by intermolecular hydrogen bond interaction, and it is demonstrated that the HPIB acts as a “highway” for the Li+ across this heterogeneous interface. Moreover, the HPIB is found to self-adsorb on the SEI surface, leading to fast Li+ transport kinetics at anode–CPE interface. Thus, the lifespan of Li|HTIT-37|Li is over 8000 h, and the critical current density exceeds 2.3 mA cm−2. The LiNi<inf>0.5</inf>Co<inf>0.2</inf>Mn<inf>0.3</inf>O<inf>2</inf>|Li and Li<inf>1.2</inf>Ni<inf>0.13</inf>Co<inf>0.13</inf>Mn<inf>0.54</inf>O<inf>2</inf>|Li battery remains stable with the HPIB-enhanced electrode process, proving the application potential of LLZTO-based CPE in high energy density SSLMB. © 2025 Wiley-VCH GmbH.

### RE247
- ZoteroKey: X5KQIXZL
- 相关性等级: A
- 发表年份: 2025
- 作者: Yang, D.; Xu, P.; Xu, C.; Zhou, Q.; Liao, N.
- 标题: Highly stable silicon oxycarbide all-solid-state batteries enabled by machined learning accelerated screening of oxides and sulfides electrolytes
- 期刊: Journal of Colloid and Interface Science
- DOI: 10.1016/j.jcis.2024.07.200
- 摘要: Traditional trial–error approach severely limits and restricts rapid development of high-performance anode and electrolytes materials, searching huge parameters space of various anode-solid electrolyte interfaces in an effective and efficient way is the key issue. Here, a novel computational strategy combining machine learning and first-principles is proposed to achieve efficient high-throughput screening of oxides and sulfides electrolytes for highly stable silicon oxycarbide all-solid-state batteries. First-principles calculations demonstrate significant compact of material type and elemental doping on interfacial compatibility between silicon oxycarbide and various electrolytes. By proposing several novel descriptors including interfacial adhesion and formation energies of frozen system with low computation cost, the amounts of demanded trainings data are significantly reduced. Gradient-boosted regression tree model shows low mean absolute errors of 0.09 and high R2 value of 0.99 for the prediction of interface formation energy, demonstrating ultrahigh accuracy and reliability of the algorithm. The present work discovers a series of uninvestigated stable anode-solid electrolytes interfacial couples for further experimental preparation. © 2024 Elsevier Inc.

### RE248
- ZoteroKey: UJFZXWCE
- 相关性等级: A
- 发表年份: 2021
- 作者: Yang, G.; Lehmann, M.L.; Zhao, S.; Li, B.; Ge, S.; Cao, P.-F.; Delnick, F.M.; Sokolov, A.P.; Saito, T.; Nanda, J.
- 标题: Anomalously high elastic modulus of a poly(ethylene oxide)-based composite electrolyte
- 期刊: Energy Storage Materials
- DOI: 10.1016/j.ensm.2020.11.031
- 摘要: The practical use of lithium metal anodes in solid-state batteries requires a polymer membrane with high lithium-ion conductivity, thermal/electrochemical stability, and mechanical strength. The primary challenge is to effectively decouple the ionic conductivity and mechanical strength of the polymer electrolytes. We report a remarkably facile single step synthetic strategy based on in-situ crosslinking of poly(ethylene oxide) (xPEO) in the presence of a woven glass fiber (GF). Such a simple method yields composite polymer electrolytes (CPE) of anomalously high elastic modulus up to 2.5 GPa over a broad temperature range (20 °C – 245 °C) that has never been previously documented. An unsupervised machine learning algorithm, K-mean clustering analysis, was implemented on the hyperspectral Raman mapping at the xPEO/GF interface. Using such a unique means, we show for the first time that the promoted mechanical strength originates from xPEO and GF interactions through dynamic hydrogen and ionic bonding. High ionic conductivity is achieved by the addition plasticizer (e.g. tetraglyme), where trifluoromethanesulfonate anions are tethered to the xPEO matrix and Li+ cations are favorably transported through coordination with the plasticizer. Further, stringent galvanostatic cycling tests indicates the CPE can be stably cycled for >3000 h in a Li-metal symmetric cell at a moderate temperature (nearly 1500 Coulombs/cm2 Li equivalents), outperforming most of the PEO-based electrolytes. The GF reinforced CPE reported here has multifunctional uses, such as solid electrolytes for all solid-state batteries and membranes for redox-flow batteries. Although the focus of this study is on lithium-based batteries, the results are equally promising for other alkali metal based batteries such as sodium and potassium. © 2020

### RE249
- ZoteroKey: 5HXVLMZF
- 相关性等级: C
- 发表年份: 2025
- 作者: Yang, Z.; Pan, J.; Wu, H.; Shi, K.; Chen, Z.; Li, J.; Huang, W.; Yang, T.; Hong, Y.; Zhang, R.; Lu, Z.; Li, J.; Liu, Q.
- 标题: Construction of high-throughput interface phase using boron containing anions to regulate solvation structure and achieve high-performance sodium metal batteries
- 期刊: Nano Energy
- DOI: 10.1016/j.nanoen.2025.111083
- 摘要: The commercialization of sodium metal batteries (SMBs) remains challenging due to the instability of the solid electrolyte interphase (SEI) and cathode electrolyte interphase (CEI), resulting in rapid capacity degradation under harsh cycling conditions. In this paper, a novel electrolyte additive, sodium difluoro-oxalate borate (NaDFOB), was developed to address these challenges. NaDFOB effectively improved the stability of the SEI/CEI by forming a solid electrolyte interphase enriched in NaF and B<inf>2</inf>O<inf>3</inf>. This modification was shown to significantly inhibit cathodic transition metal leaching and anodic sodium dendrite growth. The capacity retention of Hard Carbon (HC) || NaNi<inf>0.33</inf>Fe<inf>0.33</inf>Mn<inf>0.33</inf>O<inf>2</inf> (NFM) cylindrical battery containing BE-NaDFOB electrolyte was94.1 % after 1000 cycles of charging and discharging at 0.5 C. The electrolyte with BE-NaDFOB electrolyte is capable of stable operation at –40 °C∼60 °C in Na || NFM batteries. This work explained the effect of the introduction of the additive NaDFOB on the solvation structure of the bulk electrolyte, the decomposition mechanism of NaDFOB that formed a uniform solid electrolyte interface film (CEI/SEI) on the surface of the anode and cathode, and the rapid desolvation of sodium ions. The rapid desolvation of sodium ions contributed to the formation of a high-flux SEI (Refers to the movement and distribution of sodium ions at the solid-state incremental electrolyte (SEI) during deposition or stripping). © 2025 Elsevier Ltd

### RE250
- ZoteroKey: EYAHSZCF
- 相关性等级: D
- 发表年份: 2026
- 作者: Ye, W.; Chen, X.; Hao, X.; Xie, Y.; Gong, F.; He, L.; Han, X.; Wang, H.; Ouyang, M.
- 标题: MELODI: an explainable machine learning method for mechanistic disentanglement of battery calendar aging
- 期刊: Journal of Energy Chemistry
- DOI: 10.1016/j.jechem.2025.09.006
- 摘要: Lithium-ion batteries (LIBs) are widely deployed, from grid-scale storage to electric vehicles. LIBs remain stationary most of their service life, where calendar aging degrades capacity. Understanding the mechanisms of LIB calendar aging is crucial for extending battery lifespan. However, LIB calendar aging is influenced by multiple factors, including battery material, its state, and storage environment. Calendar aging experiments are also time-consuming, costly, and lack standardized testing conditions. This study employs a data-driven approach to establish a cross-scale database linking materials, side-reaction mechanisms, and calendar aging of LIBs. MELODI (Mechanism-informed, Explainable, Learning-based Optimization for Degradation Identification) is proposed to identify calendar aging mechanisms and quantify the effects of multi-scale factors. Results reveal that cathode material loss drives up to 91.42 % of calendar aging degradation in high-nickel (Ni) batteries, while solid electrolyte interphase growth dominates in lithium iron phosphate (LFP) and low-Ni batteries, contributing up to 82.43 % of degradation in LFP batteries and 99.10 % of decay in low-Ni batteries, respectively. This study systematically quantifies calendar aging in commercial LIBs under varying materials, states of charge, and temperatures. These findings offer quantitative guidance for experimental design or battery use, and implications for emerging applications like aerial robotics, vehicle-to-grid, and embodied intelligence systems. © 2025 Science Press
