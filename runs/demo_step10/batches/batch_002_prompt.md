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

### RE051
- ZoteroKey: TTRCTEC7
- 相关性等级: C
- 发表年份: 2025
- 作者: Etem, T.
- 标题: Interpretable machine learning for battery health insights: a LIME and SHAP-based study on EIS-derived features
- 期刊: Bulletin of the Polish Academy of Sciences Technical Sciences
- DOI: 10.24425/bpasts.2025.155033
- 摘要: This paper presents a comparative study of interpretable machine learning methods for lithium-ion battery state of health (SOH) estimation using features derived from electrochemical impedance spectroscopy (EIS) and distribution of relaxation times (DRT) analysis. Four DRT peak-area features capturing diffusion (A1), charge-transfer resistance (A2), solid-electrolyte interphase impedance (A3), and ohmic resistance (A4). These serve as inputs to five regression models: linear regression, support vector regression, k-nearest neighbors, random forest, and gradient boosting. All models achieve near-perfect predictive accuracy, demonstrating that these EIS-derived features reliably encode SOH information. To bridge the gap between high performance and transparency, we apply Local Interpretable Model-Agnostic Explanations (LIME) and SHapley Additive exPlanations (SHAP) to quantify both local and global feature importance. Our interpretability analysis reveals a unanimous consensus: the SEI-related feature (A3) dominates SOH predictions, with the charge-transfer feature (A2) as a secondary contributor, while diffusion (A1) and ohmic (A4) features play lesser roles. Cross-model and cross-method agreement underscores the physical validity of these insights and paves the way for integrating transparent, trustworthy SOH estimators into safety-critical battery management systems. © 2025 The Author(s). This is an open access article under the CC BY license (http://creativecommons.org/licenses/by/4.0/)

### RE052
- ZoteroKey: LSIITUCY
- 相关性等级: C
- 发表年份: 2019
- 作者: Evans, R.C.; Nilsson, Z.N.; Sambur, J.B.
- 标题: High-throughput single-nanoparticle-level imaging of electrochemical ion insertion reactions
- 期刊: Analytical Chemistry
- DOI: 10.1021/acs.analchem.9b03487
- 摘要: Nanoparticle electrodes are attractive for electrochemical energy storage applications because their nanoscale dimensions decrease ion transport distances and generally increase ion insertion/extraction efficiency. However, nanoparticles vary in size, shape, defect density, and surface composition, which warrants their investigation at the single-nanoparticle level. Here we demonstrate a nondestructive high-throughput electro-optical imaging approach to quantitatively measure electrochemical ion insertion reactions at the single-nanoparticle level. Electro-optical measurements relate the optical density change of a nanoparticle to redox changes of elements in the particle under working electrochemical conditions. We benchmarked this technique by studying Li-ion insertion in hexagonal tungsten oxide (h-WO<inf>3</inf>) nanorods during chronoamperometry and cyclic voltammetry. Interestingly, the optically detected current response revealed underlying processes that are hidden in the conventional electrochemical current measurements. This imaging technique may be applied to 13 nm particles and a wide range of electrochemical systems such as electrochromic smart windows, batteries, solid oxide fuel cells, and sensors. © 2019 American Chemical Society.

### RE053
- ZoteroKey: 6HJD8KZR
- 相关性等级: B
- 发表年份: 2022
- 作者: Fang, A.; Jia, X.
- 标题: Functional cathode coatings of LiH2PO4 and LiTi2(PO4)3 for solid-state batteries
- 期刊: Journal of Electrochemical Energy Conversion and Storage
- DOI: 10.1115/1.4052464
- 摘要: The interfacial reactivity and resistance between the cathode and the solid-state electrolyte (SSE) of a solid-state battery (SSB) usually lead to quite poor cycling performance and fast capacity decay. Hence, cathode coatings are generally applied to reduce cathode/SSE interfacial impedance in SSBs. In recent years, based on high-throughput screening, several promising coating materials have been recognized. In the present work, density functional theory (DFT) calculations were conducted on LiH<inf>2</inf>PO<inf>4</inf> and LiTi<inf>2</inf>(PO<inf>4</inf>)<inf>3</inf> to examine their characteristics as potential cathode coating materials. It was found that both of these materials had high oxidation potentials (>4.5 V), good chemical stability against the electrolyte and the cathode, reasonable ionic conductivity, and wide bandgaps; therefore, they can be used as outstanding cathode coating materials for SSBs. © © 2021 by ASME.

### RE054
- ZoteroKey: FTQ5XY9Q
- 相关性等级: A
- 发表年份: 2024
- 作者: Feng, L.; Wang, B.; Kim, K.; Wan, L.F.; Wood, B.C.; Heo, T.W.
- 标题: Machine-learning-assisted deciphering of microstructural effects on ionic transport in composite materials: a case study of Li7La3Zr2O12-LiCoO2
- 期刊: Energy Storage Materials
- DOI: 10.1016/j.ensm.2024.103776
- 摘要: The effective diffusivity of ionic species in multiphase materials is critical for the design and function of composite materials for electrochemical energy storage. In practice, effective diffusivity depends sensitively not only on the intrinsic diffusivities of constituting materials but also on their topological arrangement; nevertheless, these coupled contributions are oversimplified in most analytical models. Here, we combine atomistically informed mesoscale modeling and machine learning (ML) analysis to unravel how such features affect effective diffusivity in two-phase composites. Using the Li<inf>7</inf>La<inf>3</inf>Zr<inf>2</inf>O<inf>12</inf>-LiCoO<inf>2</inf> composite solid-state battery cathode as a model system, we compute effective diffusivity for 600 distinct dense polycrystalline microstructures with different topological configurations of grains, grain boundaries, and heterointerfaces. We verify that in addition to atomic-scale variabilities, microstructural feature diversity can significantly impact effective transport properties. Across the ensemble of test microstructures, this often results in bimodal distributions of effective diffusivity that encompass two qualitatively distinct operating mechanisms, which we identify via flux analysis. An ML approach reveals that the most critical determining factors for effective diffusivity are the connectivity of bulk phases and their heterointerfaces. The role of ionic mobility at the heterointerfaces is also discussed. These insights highlight the combined importance of microstructure and interface engineering in tuning the transport properties of ionic species in composite materials. Our framework can also be extended for understanding generic microstructure-property relationships in other complex multiphase materials. © 2024 Elsevier B.V.

### RE055
- ZoteroKey: 7R8IR352
- 相关性等级: B
- 发表年份: 2023
- 作者: Feng, Y.; Lin, L.; Yan, Z.; Zuo, D.; Zhu, Z.; Zeng, L.; Zhu, Y.; Wan, J.
- 标题: Discovery of high entropy garnet solid-state electrolytes via ultrafast synthesis
- 期刊: Energy Storage Materials
- DOI: 10.1016/j.ensm.2023.103053
- 摘要: Multi-elemental functional oxides are crucial for addressing global energy challenges. High entropy oxides (HEO) represent an emerging class of such materials with exceptional performance, attracting significant attention in energy research. However, the concept of high entropy exponentially expands the exploration space of related materials, making the design and discovery of high-performance HEO a challenging task. The synthesis of HEO through a highly efficient and reproducible manner is urgently needed to understand their structure-property relations and develop high-performance materials. In this study, we achieved the ultrafast synthesis of high-entropy garnet Li<inf>7+</inf><inf>a</inf><inf>-</inf><inf>c</inf><inf>-</inf><inf>2</inf><inf>d</inf>La<inf>3</inf>(A3+<inf>a</inf>B4+<inf>b</inf>C5+<inf>c</inf>D6+<inf>d</inf>)O<inf>12</inf> (A=Sc, Y, Bi; B=Zr, Mo, Sn, Te, Hf; C=Nb, Sb, Ta; D=W) in merely tens of seconds. Among the various garnets ranging from unary-garnet to denary-garnet, the quinary-garnet (Li<inf>6.6</inf>La<inf>3</inf>Zr<inf>0.4</inf>Sn<inf>0.4</inf>Sc<inf>0.4</inf>Ta<inf>0.4</inf>-Nb<inf>0.4</inf>O<inf>12</inf>) exhibits the highest ionic conductivity (3.57 × 10−4 S cm−1) and low electronic conductivity (5.26 × 10−9 S cm−1), with a high critical current density (2.4 mA cm−2) in symmetrical cells. Furthermore, via high-throughput screening of the garnet family, we discover the entropy-stabilization effect, where the synthesized garnet products are gradually stabilized into the desired pure cubic phase with increased configuration entropy. Our work demonstrates a significant step towards the rapid and accurate discovery of high-performance energy materials in the vast multi-elemental material space. © 2023 Elsevier B.V.

### RE056
- ZoteroKey: EWHCG9F9
- 相关性等级: A
- 发表年份: 2021
- 作者: Fitzhugh, W.; Chen, X.; Wang, Y.; Ye, L.; Li, X.
- 标题: Solid-electrolyte-interphase design in constrained ensemble for solid-state batteries
- 期刊: Energy & Environmental Science
- DOI: 10.1039/d1ee00754h
- 摘要: Solid-state-batteries (SSBs) represent one of the most promising directions in the energy-storage field. The development of SSBs, however, is currently limited by the complex [electro-]chemical reactions that inevitably occur at the interface of solid-state electrolyte (SSE) particles. Moreover, given the material complexity of such systems, there is no straightforward methodology for addressing these interface instabilities. In this work, a combined high-throughput ab initio computation and machine learning approach is used to study and design solid-state solid-electrolyte-interphase (SEI) with tunable electrochemical stabilities using our unique constrained ensemble description. Machine learning reveals that the ability of a solid-state SEI to be stabilized by the mechanical constriction effect is a nonconvex and nonlinear, but deterministic none-the-less, function of composition. The power of this approach is demonstrated using the interface of glass and ceramic sulfide families of solid-electrolytes. Finally, it is experimentally verified that the designed interfaces, in fact, decompose and electrochemically passivate based on our predictions. This journal is © The Royal Society of Chemistry.

### RE057
- ZoteroKey: F8DR3ACP
- 相关性等级: B
- 发表年份: 2019
- 作者: Fitzhugh, W.; Wu, F.; Ye, L.; Deng, W.; Qi, P.; Li, X.
- 标题: A high-throughput search for functionally stable interfaces in sulfide solid-state lithium ion conductors
- 期刊: Advanced Energy Materials
- DOI: 10.1002/aenm.201900807
- 摘要: Interfacial reactions between ceramic-sulfide solid-electrolytes and common electrodes have remained a major impediment to the development of solid-state lithium-ion batteries. In practice, this means that ceramic-sulfide batteries require a suitable coating material to isolate the electrolyte from the electrode materials. In this work, the interfacial stability of Li<inf>10</inf>SiP<inf>2</inf>S<inf>12</inf> with over 67 000 materials is computationally evaluated. Over 2000 materials that are predicted to form stable interfaces in the cathode voltage range and over 1000 materials for the anode range are reported on and cataloged. LiCoO<inf>2</inf> is chosen as an example cathode material to identify coating compounds that are stable with both Li<inf>10</inf>SiP<inf>2</inf>S<inf>12</inf> and a common cathode. The correlation between elemental composition and multiple instability metrics (e.g., chemical/electrochemical) is analyzed, revealing key trends in, amongst others, the role of anion selection. A new binary-search algorithm is introduced for evaluating the pseudo-phase with improved speed and accuracy. Computational challenges posed by high-throughput interfacial phase-diagram calculations are highlighted as well as pragmatic computational methods to make such calculations routinely feasible. In addition to the over 3000 materials cataloged, representative materials from the anionic classes of oxides, fluorides, and sulfides are chosen to experimentally demonstrate chemical stability when in contact with Li<inf>10</inf>SiP<inf>2</inf>S<inf>12</inf>. © 2019 WILEY-VCH Verlag GmbH & Co. KGaA, Weinheim

### RE058
- ZoteroKey: 6Z3DNIXN
- 相关性等级: C
- 发表年份: 2022
- 作者: Flores, E.; Mozhzhukhina, N.; Li, X.; Norby, P.; Matic, A.; Vegge, T.
- 标题: PRISMA: a robust and intuitive tool for high-throughput processing of chemical spectra**
- 期刊: Chemistry - Methods
- DOI: 10.1002/cmtd.202100094
- 摘要: Here we introduce PRISMA, an open-source tool to rapidly analyse large numbers of spectra into meaningful spectroscopic trends. PRISMA follows a human-in-the-loop workflow, where the user interacts with an intuitive graphical user interface to control multiple steps in the spectrum analysis process: trimming, baseline correction, and peak fitting. The tool outputs the results in an easy-to-read csv format within seconds. We describe the functionalities implemented in PRISMA and test its capabilities with three experimental cases relevant to the study of Electrochemical energy storage and conversion devices: a temperature-dependent Raman measurement of phase transitions, a linear Raman mapping of a graphite composite electrode, and an operando X-ray diffraction experiment of lithium nickel oxide composite battery electrode. The case studies demonstrate the robustness of the app and its ability to unearth insightful trends in peak parameters, which are easier to represent, interpret and further analyse with more advanced techniques. © 2022 The Authors. Published by Wiley-VCH GmbH.

### RE059
- ZoteroKey: AMYVABHS
- 相关性等级: D
- 发表年份: 2024
- 作者: Forero-Saboya, J.; Sathiya, S.
- 标题: Battery types – sodium batteries – low-temperature sodium batteries | electrolytes
- 期刊: 
- DOI: 
- 摘要: Sodium-ion batteries (NIBs) are considered as one of the main complementary energy storage devices to the common Li-ion batteries. The most successful demonstrations of Na-ion batteries rely on non-aqueous electrolytes, based on organic solvents. The development of electrolytes for NIBs faces similar challenges than the lithium case, although some differences exist particularly regarding the instability of the electrode/electrolyte interphases. The similarities and the differences between lithium and sodium with respect to electrolyte chemistry are discussed in this chapter, followed by details on different sodium electrolyte (salt, solvent and additives) in use at present, and possible prospects for future. © 2025 Elsevier Inc. All rights are reserved, including those for text and data mining, AI training, and similar technologies.

### RE060
- ZoteroKey: GYTVK698
- 相关性等级: C
- 发表年份: 2025
- 作者: Fu, L.; Kong, D.; Yang, Q.; He, Y.; Hu, H.
- 标题: Mechanical failure in trench-architectured all-solid-state batteries with composite polymer electrolytes: structural optimization guided by synergistic experimentation and coupled modeling
- 期刊: Physical Chemistry Chemical Physics
- DOI: 10.1039/d5cp02947c
- 摘要: Polymer-based trench-architectured all-solid-state batteries (ASSLIBs) offer exceptional safety and geometric adaptability for medical devices but suffer from stress-driven mechanical degradation at critical interfaces. Within these systems, composite solid polymer electrolytes (CSPE) face severe mechanical integrity challenges due to stress accumulation at trench tips and electrode interfaces. To address this, we integrate synergistic experimentation and coupled electrochemical-mechanical modeling to unravel mechanical failure and guide structural optimization. This study systematically investigates the mechanical properties of CSPE, the electrode and CSPE interfacial bonding performance and electrochemical performance. Based on these systematic experimental data, a coupled electrochemical-mechanical model integrating diffusion induced stress, viscoelastic constitutive laws, and cohesive zone theory was developed to simulate stress evolution and interface failure in trench-architectured ASSLIBs during operation. The simulations identify stress concentration at trench tips and interfacial debonding as dominant degradation mechanisms. Hence, balancing inorganic filler content, increasing trench arc radius and reducing discharge rates are proposed as optimization strategies to mitigate mechanical failure risks. This work establishes a data-driven framework for designing mechanically robust non-layered heteromorphic structural ASSLIBs by synchronizing electrolyte bulk strength, interfacial adhesion and geometric configurations.

### RE061
- ZoteroKey: NH6EMALF
- 相关性等级: B
- 发表年份: 2025
- 作者: Fu, X.; Xiao, R.; Li, H.
- 标题: Screening of zeolite framework sodium ion conductor based on machine learning potential function
- 期刊: Kuei Suan Jen Hsueh Pao/Journal of the Chinese Ceramic Society
- DOI: 10.14062/j.issn.0454-5648.20240746
- 摘要: Introduction All-solid-state batteries (ASSBs), which replace flammable organic-based liquid electrolytes into ion-conducting solids, are expected to address the safety challenges for conventional lithium-ion batteries. Solid-state electrolyte materials as the most important constituent in ASSBs can be classified as oxide, sulfide, and halide solid-state electrolytes according to the anion type in the structural framework. To improve the efficiency of solid-state electrolytes in ion transport, some research efforts focus on the structural features suitable for cation migration events. Zeolite is a type of inorganic crystalline material made up of vertex-connected TO<inf>4</inf> tetrahedra (i.e., T = Si, Al, P, etc.) with ordered microporous structures. They have one-, two-, or three-dimensional channel systems and cation exchange capabilities, which make them ideal for use as fast ion conductors. Zeolite membranes with a close-packed structure have a low electronic conductivity (i.e., 1.5 × 10–10 S/cm), making them an ideal option for solid-state batteries due to the high stability to air components and ability to reduce dendrite growth. In this paper, the molecular dynamics (MD) simulations of zeolite structures of relatively large sizes were accelerated via training a machine learning interatomic potential function (MLIP) with a good generalization ability, in turn screening zeolite structural frameworks suitable for Na+ transport as promising solid-state electrolytes for sodium ions in ASSBs. Methods The zeolite structure was characterized using the Smooth Overlap of Atomic Positions (SOAP) descriptor method provided by a software package named DScribe. Ab initio arithmetic molecular dynamics (AIMD) data used to construct the training dataset were computed by the Vienna Ab initio Simulation Package (VASP). The projector-augmented-wave (PAW) pseudopotential method and the Perdew-Burke-Ernzerhof (PBE) generalized gradient approximation (GGA) function were used for the first-principles calculations, and the centre of the Γ-point in the Brillouin zone was chosen as the k-point, the NVT systematic and the Nosé-Hoover thermostat were used for the simulations, and a Nosé-mass corresponding to a period of 40 time steps was chosen (SMASS = 0, a simulation time-step of 1 fs, and a simulation temperature of 1000 K). The MLIP model was based on the Nosé-Hoover model. The MLIP was fine-tuned based on a pretrained model of the Crystal Hamiltonian Graph Neural Network (CHGNet) with the energy and force calculated by AIMD as target values, and the model was trained with a learning rate of 10–3. The trained CHGNet potential function was embedded into the Atomic Simulation Environment (ASE) library to carry out the MD simulations under the NVT regime with a simulation step of 1 fs and a total simulation duration of 100 ps. Results and discussion The CHGNet pretrained model is based on the first-principles computational data of more than 1.5 million inorganic structures in the Materials program database, and it needs to be fine-tuned via adding the relevant data to achieve the better results when used for the computation of specific systems. To ensure that the data in the training set are applicable to all zeolite structures in the Na–Si–Al–O quaternary, the SOAP descriptors are used to select the ten structures with the differences in structural frameworks for the construction of the dataset, and the model obtained by training is capable of achieving a superior generalization in terms of simulated temperatures and systems. The model is used to select 18 representative structures from 124 zeolite structures for MD simulations at 1200 K. In most of the structures, Na+ is moved slightly and adsorbed to the edge of the pore channel, and only Na+ in ACO framework (ICSD 027717) is able to achieve a high enough mean-square displacement (MSD) of more than 800 Å2, which is extrapolated to obtain a potential barrier of 0.25 eV and an extrapolated room temperature ionic conductivity of 2.66 mS/cm after supplementing the multi-temperature simulation data. This is promising to be investigated as an important zeolite-structured solid-state electrolyte. Conclusions In this work, different structures selected by SOAP descriptors were used to fine-tune the CHGNet potential function model to obtain MLIP with a better generalization ability in the Na–Si–Al–O quaternary system. Using this MLIP for MD simulations indicated that in most of the zeolite structures Na ions could be adsorbed far away from the cavity centre and could not form a continuous transport channel, but the ACO framework (ICSD 027717) with a migration barrier of 0.25 eV and an extrapolated room-temperature ionic conductivity of 2.66 mS/cm occurred. Na+ ions could be transported rapidly with the help of a pore structure, and it could be considered as a solid-state sodium battery electrolyte material for further studies. © 2025 Chinese Ceramic Society. All rights reserved.

### RE062
- ZoteroKey: GYYH9LYE
- 相关性等级: B
- 发表年份: 2020
- 作者: Gao, B.; Jalem, R.; Tateyama, Y.
- 标题: Surface-dependent stability of the interface between garnet Li7La3Zr2O12 and the Li metal in the all-solid-state battery from first-principles calculations
- 期刊: ACS Applied Materials & Interfaces
- DOI: 10.1021/acsami.9b23019
- 摘要: The garnet-type Li<inf>7</inf>La<inf>3</inf>Zr<inf>2</inf>O<inf>12</inf> (LLZO) solid electrolyte is of particular interest because of its good chemical stability under atmospheric condition, suitable for practical all-solid-state batteries (ASSBs). However, recent works observed electrochemical instability at the LLZO/Li interfaces. Herein, we have revealed the origin of the instability by performing a comprehensive first-principles investigation with a high-throughput interface structure search scheme, based on the density functional theory framework. Based on the constructed phase diagrams of low-index surfaces, we found that the coordinatively unsaturated (i.e. coordination number < 6) Zr sites exist widely on the low-energy LLZO surfaces. These undercoordinated Zr sites are reduced once the LLZO surface is in contact with the Li metal, leading to chemical instability of the LLZO/Li interface. Besides, the calculated formation and adhesion energies of interfaces suggest that the Li wettability on the LLZO surface is dependent on the termination structure. The employment of the approaches such as by controlling the synthesis atmosphere are needed for preventing the reduction of LLZO against the Li metal. The present analysis with comprehensive first-principles calculations provides a novel perspective for the rational optimization of the interface between LLZO electrolyte and Li metal anode in the ASSB. © © 2020 American Chemical Society.

### RE063
- ZoteroKey: RQTKQCTH
- 相关性等级: B
- 发表年份: 2021
- 作者: Gasper, P.; Gering, K.; Dufek, E.J.; Smith, K.
- 标题: Challenging practices of algebraic battery life models through statistical validation and model identification via machine-learning
- 期刊: Journal of the Electrochemical Society
- DOI: 10.1149/1945-7111/abdde1
- 摘要: Various modeling techniques are used to predict the capacity fade of Li-ion batteries. Algebraic reduced-order models, which are inherently interpretable and computationally fast, are ideal for use in battery controllers, technoeconomic models, and multi-objective optimizations. For Li-ion batteries with graphite anodes, solid-electrolyte-interphase (SEI) growth on the graphite surface dominates fade. This fade is often modeled using physically informed equations, such as square-root of time for predicting solvent-diffusion limited SEI growth, and Arrhenius and Tafel-like equations predicting the temperature and state-of-charge rate dependencies. In some cases, completely empirical relationships are proposed. However, statistical validation is rarely conducted to evaluate model optimality, and only a handful of possible models are usually investigated. This article demonstrates a novel procedure for automatically identifying reduced-order degradation models from millions of algorithmically generated equations via bi-level optimization and symbolic regression. Identified models are statistically validated using cross-validation, sensitivity analysis, and uncertainty quantification via bootstrapping. On a LiFePO4/Graphite cell calendar aging data set, automatically identified models utilizing square-root, power law, stretched exponential, and sigmoidal functions result in greater accuracy and lower uncertainty than models identified by human experts, and demonstrate that previously known physical relationships can be empirically "rediscovered"using machine learning. © 2021 The Author(s). Published on behalf of The Electrochemical Society by IOP Publishing Limited.

### RE064
- ZoteroKey: IDGDLHY6
- 相关性等级: C
- 发表年份: 2025
- 作者: Gendron, D.M.; Torabi, A.; Wanees, M.; Dsouza, M.S.; Feddersen, B.; Holme, T.
- 标题: Method—a high-throughput technique for unidirectional critical current density testing of solid electrolyte materials
- 期刊: Journal of the Electrochemical Society
- DOI: 10.1149/1945-7111/ada740
- 摘要: Work on solid electrolytes for rechargeable lithium-based batteries is motivated by the potential benefits of lithium-metal anodes for a variety of applications, including electric vehicles. Dendrite formation has been the key challenge preventing commercialization of rechargeable lithium-metal batteries, so establishing, validating, and improving the dendrite resistance of electrolytes is a key enabler of progress in the field. Typical symmetric cycling tests of Li-Li cells introduce operational and theoretical limitations which compromise the data produced and the conclusions which can be drawn from such testing. A high-throughput technique for unidirectional critical current density testing is presented which has allowed the development of a solid electrolyte capable of withstanding current densities of at least 300 mA cm−2. The theoretical and empirical basis for this testing methodology is outlined, results are presented and analyzed, and best practices for critical current density testing of solid electrolyte materials are proposed. © 2025 The Author(s). Published on behalf of The Electrochemical Society by IOP Publishing Limited.

### RE065
- ZoteroKey: 9EJMU47S
- 相关性等级: A
- 发表年份: 2024
- 作者: Grieder, A.; Kim, K.; Wan, L.F.; Chapman, J.; Wood, B.C.; Adelstein, N.
- 标题: Effects of nonequilibrium atomic structure on ionic diffusivity in LLZO: a classical and machine learning molecular dynamics study
- 期刊: Journal of Physical Chemistry C
- DOI: 10.1021/acs.jpcc.4c00171
- 摘要: To improve the performance of electrochemical devices, it is essential to understand the effects of nonequilibrium motifs in solids, such as grain boundaries, amorphous phases, and highly strained regions, on atomic-scale transport and stability. Molecular dynamics simulations are used to explore the combined effect of far-from-equilibrium atomic structures and the choice of interatomic potential on ionic diffusivity predictions for Li<inf>7</inf>La<inf>3</inf>Zr<inf>2</inf>O<inf>12</inf> (LLZO), a promising solid electrolyte for all-solid-state batteries. Amorphization and high strain are considered using both classical Buckingham interatomic potentials and machine learning force fields. We find that both crystalline expansion and amorphization tend to slow diffusion, although the different physical encodings in the two potentials impact the properties in different ways. We trace these variations to a combination of structural and transport factors, the contributions of which are deconvoluted computationally. Graph-based analysis reveals that the variations for amorphous LLZO arise from the connectivity of diffusion pathways within the predicted structures, which generally correlates with diffusivity and is notably higher for structures generated by the machine learning force fields. Our study provides additional insight into the relationship between atomic structure and diffusivity in LLZO, while also highlighting the need for care in choosing and validating potentials to simulate far from equilibrium structures. © 2024 American Chemical Society.

### RE066
- ZoteroKey: XK3RL9HE
- 相关性等级: B
- 发表年份: 2022
- 作者: Guo, H.; Wang, Q.; Urban, A.; Artrith, N.
- 标题: Artificial intelligence-aided mapping of the structure-composition-conductivity relationships of glass-ceramic lithium thiophosphate electrolytes
- 期刊: Chemistry of Materials
- DOI: 10.1021/acs.chemmater.2c00267
- 摘要: Lithium thiophosphates (LPSs) with the composition (Li<inf>2</inf>S)<inf>x</inf>(P<inf>2</inf>S<inf>5</inf>)<inf>1-x</inf>are among the most promising prospective electrolyte materials for solid-state batteries (SSBs), owing to their superionic conductivity at room temperature (>10-3S cm-1), soft mechanical properties, and low grain boundary resistance. Several glass-ceramic (gc) LPSs with different compositions and good Li conductivity have been previously reported, but the relationship among composition, atomic structure, stability, and Li conductivity remains unclear due to the challenges in characterizing noncrystalline phases in experiments or simulations. Here, we mapped the LPS phase diagram by combining first-principles and artificial intelligence (AI) methods, integrating density functional theory, artificial neural network potentials, genetic-algorithm sampling, and ab initio molecular dynamics simulations. By means of an unsupervised structure-similarity analysis, the glassy/ceramic phases were correlated with the local structural motifs in the known LPS crystal structures, showing that the energetically most favorable Li environment varies with the composition. Based on the discovered trends in the LPS phase diagram, we propose a candidate solid-state electrolyte composition, (Li<inf>2</inf>S)<inf>x</inf>(P<inf>2</inf>S<inf>5</inf>)<inf>1-x</inf>(x ∼0.725), that exhibits high ionic conductivity (>10-2S cm-1) in our simulations, thereby demonstrating a general design strategy for amorphous or glassy/ceramic solid electrolytes with enhanced conductivity and stability. © 2022 American Chemical Society.

### RE067
- ZoteroKey: N44H4F89
- 相关性等级: A
- 发表年份: 2024
- 作者: Guo, X.; Wang, Z.; Yang, J.-H.; Gong, X.-G.
- 标题: Machine-learning assisted high-throughput discovery of solid-state electrolytes for Li-ion batteries
- 期刊: Journal of Materials Chemistry A
- DOI: 10.1039/d4ta00721b
- 摘要: The development of high-performance solid-state lithium-ion batteries (LIBs) requires designing solid-state electrolytes (SEs) with high ionic conductivity and excellent electrochemical stability. Here, we report 130 novel materials as promising SEs, identified through large-scale high-throughput calculations. These calculations employed a universal machine-learning interatomic potential (ML-IAP) as a surrogate model for density functional theory (DFT). In calculating the Li+ conductivity of well-known conductors, we found that the universal ML-IAP tends to underestimate the activation energy for Li+ conductivity by about 150 meV compared to DFT calculations. To identify practical SEs, we parameterized screening criteria for key material properties including synthesizability, interfacial stability, and ionic conductivity. We then established a tiered workflow for the accurate and efficient assessment of potential SEs. Additionally, we developed a tree-based ML model to unravel the relationship between structure, chemistry, and conductivity. Our findings indicate that features such as maximum packing efficiency, volume per atom, packing fraction, and differences in electronegativity are crucial in influencing Li+ conduction. This work not only introduces novel SEs vital for the advancement of solid-state LIBs but also showcases the potential of ML in material innovation. © 2024 The Royal Society of Chemistry.

### RE068
- ZoteroKey: IUB8SEF8
- 相关性等级: A
- 发表年份: 2024
- 作者: Harper, A.F.; Huss, T.; Köcher, S.S.; Scheurer, C.
- 标题: Tracking Li atoms in real-time with ultra-fast NMR simulations
- 期刊: Faraday Discussions
- DOI: 10.1039/d4fd00074a
- 摘要: We present for the first time a multiscale machine learning approach to jointly simulate atomic structure and dynamics with the corresponding solid state Nuclear Magnetic Resonance (ssNMR) observables. We study the use-case of spin-alignment echo (SAE) NMR for exploring Li-ion diffusion within the solid state electrolyte material Li<inf>3</inf>PS<inf>4</inf> (LPS) by calculating quadrupolar frequencies of 7Li. SAE NMR probes long-range dynamics down to microsecond-timescale hopping processes. Therefore only a few machine learning force field schemes are able to capture the time- and length scales required for accurate comparison with experimental results. By using a new class of machine learning interatomic potentials, known as ultra-fast potentials (UFPs), we are able to efficiently access timescales beyond the microsecond regime. In tandem, we have developed a machine learning model for predicting the full 7Li electric field gradient (EFG) tensors in LPS. By combining the long timescale trajectories from the UFP with our model for 7Li EFG tensors, we are able to extract the autocorrelation function (ACF) for 7Li quadrupolar frequencies during Li diffusion. We extract the decay constants from the ACF for both crystalline b-LPS and amorphous LPS, and find that the predicted Li hopping rates are on the same order of magnitude as those predicted from the Li dynamics. This demonstrates the potential for machine learning to finally make predictions on experimentally relevant timescales and temperatures, and opens a new avenue of NMR crystallography: using machine learning dynamical NMR simulations for accessing polycrystalline and glass ceramic materials. © The Royal Society of Chemistry 2025.

### RE069
- ZoteroKey: F732X7QB
- 相关性等级: C
- 发表年份: 2021
- 作者: Hatzell, K.B.; Zheng, Y.
- 标题: Prospects on large-scale manufacturing of solid state batteries
- 期刊: MRS Energy and Sustainability - a Review Journal
- DOI: 10.1557/s43581-021-00004-w
- 摘要: Highlights: Widespread deployment of solid state batteries requires facile, high-throughput coating processes. Solid state batteries that utilize energy dense anodes may have similar manufacturing costs as traditional lithium ion batteries. Abstract: Widespread deployment of renewable energy and electrification of transportation are necessary to decrease greenhouse gas emissions. All solid-state batteries that employ a solid electrolyte, instead of a liquid electrolyte, are well suited for energy dense anodes (e.g., Li metal, Si, etc.) and may be capable of extending the current driving range of an electric vehicles by nearly 2 ×. However, to achieve giga-scale capacities relevant to the EV market large-scale manufacturing approaches are necessary. Solid-state batteries are likely to adopt coating techniques and processing approaches similar to solid oxide fuel cells and conventional battery systems. While control over microstructure, interfaces, and thickness are paramount for achieving long lifetimes, processing speed governs cost and scalability. This perspective highlights the state-of-the-art for solid-state battery manufacturing approaches and highlights the importance of utilizing conventional battery manufacturing approaches for achieving price parity in the near term. Decreasing material costs and improving cell architecture (biploar) may further decrease manufacturing costs. Graphic abstract: [Figure not available: see fulltext.] © 2021, The Author(s), under exclusive licence to The Materials Research Society.

### RE070
- ZoteroKey: QQNJPQUR
- 相关性等级: C
- 发表年份: 2020
- 作者: He, R.; Bai, X.; Wei, A.; Zhang, L.; Liu, Z.
- 标题: Electrochemical properties study on NCM622 by in suit modification of Mg and F
- 期刊: 
- DOI: 10.1088/1742-6596/1605/1/012166
- 摘要: With the rapid development of portable electronic products and electric cars, higher requirements are put forward for the performance of high energy density lithium ion battery. Nickel-rich layered metal oxides with higher energy density and lower raw material cost are considered as ideal cathode materials for lithium ion batteries. However, the structural defects and unstable interfacial chemical properties make the electrochemical properties degrade and reduce the safety of the material. Based on the previous work, this project synthesized NCM622 materials by solid phase method, and studied the influence of F, Mg and MgF2 on the comprehensive electrochemical properties of NCM622 materials. The relationship between microstructure and electrochemical properties of the materials was studied.. © 2020 Published under licence by IOP Publishing Ltd.

### RE071
- ZoteroKey: 4ZEVRTUC
- 相关性等级: A
- 发表年份: 2024
- 作者: Heo, G.; Soon, A.; Lee, T.
- 标题: Data-mining fluoride-based solid-state electrolytes for monovalent metal batteries
- 期刊: Journal of Materials Chemistry A
- DOI: 10.1039/d4ta04553j
- 摘要: Developing a high-performance solid-state electrolyte (SSE) for Li and Na metal anodes in high-energy-density batteries involves several challenges, including the need for a material with high ionic conductivity, good mechanical properties, and good compatibility with the anode material. To address these challenges this data-mined study systematically screens and analyzes SSE materials for Li and Na metal batteries (LMBs and NMBs), with a focus on their mechanical deformability - a pivotal yet often-overlooked aspect in high-throughput research. The research employs data-driven materials screening using the Materials Project database, utilizing filters to identify suitable SSEs based on key material-focused requirements, such as low electronic conductivity, chemical and electrochemical (interface) stability, and good mechanical deformability. Our findings reveal that ternary metal fluorides emerge as optimal SSEs for both LMB and NMB systems, exhibiting exceptional mechanical deformability and interfacial stability with the electrodes compared to conventional SSEs. Through machine learning-accelerated molecular dynamics simulations, we efficiently predict and determine the Li and Na ionic diffusivity for the selected fluorides. While most compounds in the refined list have been experimentally synthesized and reported in the literature, the majority of them have not been tested as potential Li or Na-ion conductors. Noteworthy SSE candidates identified include Li<inf>3</inf>ScF<inf>6</inf>, NaPrF<inf>4</inf>, and Na<inf>3</inf>HfF<inf>7</inf>, and these hold great promise for LMB and NMB applications. © 2024 The Royal Society of Chemistry.

### RE072
- ZoteroKey: XCJMWMHU
- 相关性等级: A
- 发表年份: 2022
- 作者: Holekevi Chandrappa, M.L.; Qi, J.; Chen, C.; Banerjee, S.; Ong, S.P.
- 标题: Thermodynamics and kinetics of the cathode-electrolyte interface in all-solid-state Li-S batteries
- 期刊: Journal of the American Chemical Society
- DOI: 10.1021/jacs.2c07482
- 摘要: Lithium-sulfur batteries (LSBs) are among the most promising energy storage technologies due to the low cost and high abundance of S. However, the issue of polysulfide shuttling with its corresponding capacity fading is a major impediment to its commercialization. Replacing traditional liquid electrolytes with solid-state electrolytes (SEs) is a potential solution. Here, we present a comprehensive study of the thermodynamics and kinetics of the cathode-electrolyte interface in all-solid-state LSBs using density functional theory based calculations and a machine learning interatomic potential. We find that among the major solid electrolyte chemistries (oxides, sulfides, nitrides, and halides), sulfide SEs are generally predicted to be the most stable against the S8 cathode, while the other SE chemistries are predicted to be highly electrochemically unstable. If the use of other SE chemistries is desired for other reasons, several binary and ternary sulfides (e.g., LiAlS2, Sc2S3, Y2S3) are predicted to be excellent buffer layers. Finally, an accurate moment tensor potential to study the S8|β-Li3PS4 interface was developed using an active learning approach. Molecular dynamics (MD) simulations of large interface models (>1000s atoms) revealed that the most stable Li3PS4(100) surface tends to form interfaces with S8 with 2D channels and lower activation barriers for Li diffusion. These results provide critical new insights into the cathode-electrolyte interface design for next-generation all-solid-state LSBs. © 2022 American Chemical Society.

### RE073
- ZoteroKey: 9PTCM2FU
- 相关性等级: A
- 发表年份: 2025
- 作者: Hou, W.; Li, D.; Zhang, G.; Li, F.; Ge, H.; Du, A.; Li, Z.; Yang, Q.-H.; Song, K.; Yang, C.
- 标题: Deciphering key features determining electrochemical stability and conductivity of halide solid-state electrolytes
- 期刊: Advanced Functional Materials
- DOI: 10.1002/adfm.202524886
- 摘要: Halide solid-state electrolytes (HSSEs) are promising electrolytes for all-solid-state batteries (ASSBs), benefiting from their high ionic conductivity and compatibility with high-voltage cathodes. However, HSSEs exhibit poor interfacial stability against anodes (such as lithium (Li) metal and Li alloys), and interlayers are commonly introduced to circumvent the interfacial instability, which would reduce the overall energy density. Meanwhile, the underlying factors governing the stability of HSSEs against anodes remain poorly understood. Herein, key predictors of stability against anodes and ionic conductivity are identified using a series of Li<inf>a</inf>ZrCl<inf>b</inf>O<inf>c</inf>Br<inf>d</inf>F<inf>e</inf> (LZOXs) solid-state electrolytes through multi-anion substitution and chemistry-informed machine learning. As a result, the optimal composition, Li<inf>2</inf>ZrCl<inf>4.4</inf>O<inf>0.4</inf>Br<inf>0.4</inf>F<inf>0.4</inf> (LZOX) enables 1500 h of stable cycling in LiAl symmetric cells and achieves 200 cycles at 0.5 C and 600 cycles at 2 C in LiCoO<inf>2</inf> ASSBs without anode interlayers, effectively doubling the cycling life. More importantly, chemistry-informed machine learning deciphers key features—especially electronegativity for interfacial stability and cationic polarization for ionic conductivity—in the design of HSSEs, offering a strategy to develop HSSEs with enhanced compatibility toward high-performance ASSBs. © 2025 Wiley-VCH GmbH.

### RE074
- ZoteroKey: ZU6TXMLN
- 相关性等级: B
- 发表年份: 2019
- 作者: Houchins, G.; Krishnamurthy, D.; Viswanathan, V.
- 标题: The role of uncertainty quantification and propagation in accelerating the discovery of electrochemical functional materials
- 期刊: MRS Bulletin
- DOI: 10.1557/mrs.2019.45
- 摘要: Density functional theory (DFT) has proved to be exceptionally successful in rationalizing trends in activity and functionality for electrochemical functional materials. With continued increases in computing power, there has been an increased interest in high-Throughput materials discovery and design based on a few descriptors to scan the phase space en masse for thousands of potential candidates, which could be made technologically and commercially viable. However, given fundamental accuracy limitations associated with DFT, the success of high-Throughput material discovery efforts has been limited. In this review, we suggest an additional dimension to aid in high-Throughput material discovery related to uncertainty quantification and propagation, which provides a more realistic picture of the likelihood of new candidate materials to improve upon known materials. We demonstrate the approach and its utility through two case studies: (1) electrocatalyst materials for their activity and selectivity for the oxygen reduction reaction, and (2) cathode materials for Li-ion batteries based on Ni-Mn-Co oxides. The ease with which uncertainty quantification and propagation can be incorporated into traditional high-Throughput material discovery with almost no additional computational cost allows for its proposed wide usage. © Materials Research Society 2019 A.

### RE075
- ZoteroKey: Q7BTGAGP
- 相关性等级: D
- 发表年份: 2006
- 作者: Hsu, K.H.; Ferreira, P.M.; Fang, N.
- 标题: Direct nanopatterning with solid ionic stamping
- 期刊: 
- DOI: 10.1115/IMECE2006-13441
- 摘要: Among the subtractive fabrication techniques nanoimprint lithography followed by metal etching processes3,4,5 provides features with size down to tens of nanometers6,7. With the aid of high strength tool, the resolution of electrochemical machining (ECM) has been pushed to sub-hundred nanometer regime4. As much as the high resolution it is capable of, nanoimprint lithography followed by metal etching processes bears the multi-step, complex lithography processes that require stringent process environment control and high-cost equipments. Similarly, the pattern dimension fidelity and pattern geometry of the transferred feature is limited by the current density distribution in the liquid-state electrolyte and its physical properties. Effort has been on developing patterning techniques and logic devices that are based on the ionic mass transport property in solid electrolytes. A quantized conductance atomic switch that operates at 1MHz with 0.6V of driving potential has been developed wherein silver mobile atoms bridges and opens the tunneling gap between Pt and silver sulfide wires when driven by a gate potential8. Nanopatterning techniques utilizing local metal cluster deposition and dissolution have also been developed to achieve sub-hundred nanometer line writing and dot deposition with scanning probe microscopy9,10,11. Here we present a novel solid state ionic subtractive stamping technique which provides nanoscale patterning of metallic features with high resolution. Developed based upon a single-step electrochemical material dissolution process in ambient conditions, this technique offers high throughput and high fidelity in metal pattern transfer at nanoscale, as well as the flexibility to be used for various kinds of metals and to be integrated with other nano-fabrication techniques for applications such as chemical sensors and photonic structures. Shown in Figure 1 is a model of ionic migration of silver species in a solid-state ionic conductor, silver sulfide. When subjected to an electric field applied across a silver-silver sulfide interface through anode and cathode attached to them respectively, in achieving the equilibrium of the electrochemical potential of silver atoms in the silver substrate and that in silver sulfide, silver atoms in the substrate oxidize into mobile ions and electrons. These mobilized silver ions then move freely from the interface through the conduction channels in the silver sulfide bulk towards the cathode. Upon receiving electrons when reaching cathode, silver ions reduce back to atoms and deposit on the interface between the cathode and Ag<inf>2</inf>S. The oxidation at the interface between anode and Ag <inf>2</inf>S is an ideal tool for surface micromachining in that mass transport only occurs at the portion of the surfaces of anode where actual physical contact exists, making it an ideal tool for pattern transfer. In our preliminary experiments, silver sulfide and silver substrate were chosen and stamping apparatus was built to perform solid state ionic subtractive stamping. Stamping was performed with the chronoamperometry operation mode of the Potentiostat for chosen potentials. Stampings were also run with a fixed potential of 0.3V but different lengths of time for stamping rate analysis. Shown in figure 2 are the SEM images of the silver sulfide stamp and the produced silver feature. The lateral resolution achieved is 120nm for line width. Shown in figure 3 are the stamping depths measured at different time steps of a stamping process and the calculated stamping rates at different time steps. The silver removal rate throughout the stamping process is found to remain the same. The constant stamping rate suggests constant ionic conduction which means constant ionic conductivity-the ionic conductivity of silver sulfide remains constant irrespective of silver concentration change, or the composition of the silver sulfide stamp. This is in good agreement with Hebb and Wagner12,13 in their electrochemical measurements of silver sulfide which states that ionic conductivity of silver sulfide is almost independent of composition, given the structure of ß-form silver sulfide is quite open and the considerable freedom in the disposition of silver ions. The rough surface of the generated features seen in figure 2 is thought to be due to the small depth of the pattern on the silver sulfide stamp which causes undesirable etch of silver and pulling of silver grains; the characterization and optimization of it is currently being investigated. To conclude, we have demonstrated a unique technique to pattern metal with sub-micron resolution in a high-throughput stamping process. The process is a solid-state, room temperature process that is highly compatible with a large variety of process technologies. In our initial attempt, a lateral resolution of 120nm is achieved. Copyright © 2006 by ASME.

### RE076
- ZoteroKey: FLQWZ26D
- 相关性等级: B
- 发表年份: 2023
- 作者: Hu, T.; Tian, J.; Dai, F.; Wang, X.; Wen, R.; Xu, S.
- 标题: Impact of the local environment on Li ion transport in inorganic components of solid electrolyte interphases
- 期刊: Journal of the American Chemical Society
- DOI: 10.1021/jacs.2c11521
- 摘要: The spontaneously formed passivation layer, the solid electrolyte interphase (SEI) between the electrode and electrolyte, is crucial to the performance and durability of Li ion batteries. However, the Li ion transport mechanism in the major inorganic components of the SEI (Li<inf>2</inf>CO<inf>3</inf> and LiF) is still unclear. Particularly, whether introducing an amorphous environment is beneficial for improving the Li ion diffusivity is under debate. Here, we investigate the Li ion diffusion mechanism in amorphous LiF and Li<inf>2</inf>CO<inf>3</inf> via machine-learning-potential-assisted molecular dynamics simulations. Our results show that the Li ion diffusivity in LiF at room temperature cannot be accurately captured by the Arrhenius extrapolation from the high temperature (>600 K) diffusivities (difference of ∼2 orders of magnitude). We reveal that the spontaneous formation of Li-F regular tetrahedrons at low temperatures (<500 K) leads to an extremely low Li ion diffusivity, suggesting that designing an amorphous bulk LiF-based SEI cannot help with the Li ion transport. We further show the critical role of Li<inf>2</inf>CO<inf>3</inf> in suppressing the Li-F regular tetrahedron formation when these two components of SEIs are mixed. Overall, our work provides atomic insights into the impact of the local environment on Li ion diffusion in the major SEI components and suggests that suppressing the formation of large-sized bulk-phase LiF might be critical to improve battery performance. © 2022 American Chemical Society.

### RE077
- ZoteroKey: USEQVN5K
- 相关性等级: A
- 发表年份: 2024
- 作者: Hu, T.; Xu, L.; Dai, F.; Zhou, G.; Fu, F.; Wang, X.; Li, L.; Ai, X.; Xu, S.
- 标题: Impact of amorphous LiF coating layers on cathode-electrolyte interfaces in solid-state batteries
- 期刊: Advanced Functional Materials
- DOI: 10.1002/adfm.202402993
- 摘要: High interfacial resistance between electrodes and solid-state electrolyte is the major cause for the failure of all-solid-state Li-ion batteries. Spontaneous (electro)chemical reactions and poor Li-ion diffusion at the interfaces are closely related to this increased impedance. Although introducing a coating layer can mitigate interfacial reactions and structural reconstruction, it may also lead to poor Li-ion diffusion. Balancing this trade-off therefore is crucial for the design of coating layer materials. In this study, the impact of the amorphous LiF (a-LiF) coating layer on interfacial structural reconstruction and Li-ion diffusion at the LiCoO<inf>2</inf>/Li<inf>6</inf>PS<inf>5</inf>Cl solid-state interface is explicitly elucidated via machine-learning-assisted molecular dynamics (MD) simulations. It is found that the a-LiF can effectively protect the P-S tetrahedron local structures in Li<inf>6</inf>PS<inf>5</inf>Cl but cannot suppress the formation of side product S<inf>2</inf> dimers. It is further discovered that once the a-LiF coating exceeds a certain critical thickness, emergence of ordered local structures will inhibit Li-ion diffusion. The simulations propose that the optimal thickness of the coating layer is around 1 nm. Overall, the work provides a microscopic understanding for effects of the a-LiF coating layer on the structural and kinetic properties of cathode-solid electrolyte interfaces and can guide the design of interfacial coating materials for solid-state batteries. © 2024 Wiley-VCH GmbH.

### RE078
- ZoteroKey: AGFWZ8SY
- 相关性等级: A
- 发表年份: 2024
- 作者: Huang, P.; Guo, Z.-S.
- 标题: Framework for electrochemical-mechanical behavior of all-solid-state batteries: from the reconstruction method to multi-physics and multi-scale modeling
- 期刊: International Journal of Solids and Structures
- DOI: 10.1016/j.ijsolstr.2024.113078
- 摘要: All-solid-state batteries (ASSBs) are high-energy, high-power batteries. To enhance the understanding of the electrochemical-mechanical behavior in ASSBs across different scales, we developed a multi-physics and multi-scale modeling framework. This framework incorporates elastoplastic finite deformation and electrode microstructures of ASSBs, and the role of gradient plasticity in the governing equation for multiple physical fields was discussed. Utilizing X-ray computed tomography, we reconstructed the microstructure through a machine learning (ML)-informed image segmentation process. Our study clarifies the impact of electrode microstructures on concentration, stress, voltage, delamination and buckling from AM to electrode scale. Comparative analysis of the Feret diameter distribution of active materials (AMs) shows that ML-informed image segmentation outperforms two traditional segmentation methods. We observed that the asynchronous diffusion saturation of AMs, varying in shape and size, significantly influences the electrochemical-mechanical behavior of ASSBs, resulting in complicated debonding indices and J-integral distribution at the interface. The proposed upscaling homogenization procedure is demonstrated to be efficient for buckling analysis, with the shape mode closely matching existing experimental observations. These results shed light on the critical multi-physics and multi-scale coupling mechanisms in ASSBs. © 2024 Elsevier Ltd

### RE079
- ZoteroKey: RHPARUYT
- 相关性等级: A
- 发表年份: 2025
- 作者: Huang, P.; Yang, Z.; Liu, Y.; Yu, P.; Liu, B.; Xu, M.; Avdeev, M.; Shi, S.
- 标题: A database of composition-processing-performance parameters for over 400 inorganic-polymer composite solid-state electrolytes
- 期刊: Advanced Theory and Simulations
- DOI: 10.1002/adts.202501125
- 摘要: Inorganic-polymer composite solid-state electrolytes (IPCSEs), which combine the advantages of inorganic fillers and polymer matrices, have emerged as promising candidates for all-solid-state batteries. However, achieving high ionic conductivity at room-temperature remains challenging due to interfacial phase effects, percolation-threshold limitations, and processing-induced structural defects. Moreover, the fragmentation and heterogeneity of existing literature data complicates systematic optimization, necessitating a unified database for data-driven discovery. Here, a comprehensive and traceable database is constructed by extracting and consolidating data from peer-reviewed literature, encompassing material compositions, processing conditions, and electrolyte performance for over 400 IPCSEs. Through Pearson correlation analysis, which quantifies a linear relationship between variables, key factors influencing ionic conductivity are identified, including filler type, content, and morphology. To validate the database's utility, a machine-learning-ready dataset is constructed and tassorted predictive models are trained. Experimental results show that the ionic conductivity prediction performance of support vector regression reaches an R2 of 0.90, demonstrating high-quality of the dataset and the promising utility for design optimization and quantitative assessment of composition-processing-performance relationships. This work not only offers a structural database for artificial-intelligence-driven electrolyte development but also translates data-driven insights into practical tools for advancing solid-state battery materials. © 2025 Wiley-VCH GmbH.

### RE080
- ZoteroKey: 6XVSQBD3
- 相关性等级: A
- 发表年份: 2025
- 作者: Huang, Y.; Chen, S.; Yu, X.; Zhou, J.; Su, C.; Fu, Y.; Guo, Y.; Bo, S.-H.; Zhu, H.
- 标题: Revealing the optimal cycling intervals and atomic-scale mechanisms of alkaline alloy anodes for solid-state batteries
- 期刊: Nano Energy
- DOI: 10.1016/j.nanoen.2025.111227
- 摘要: Alkaline alloy anodes present a promising alternative to pure Li or Na anodes for solid-state batteries. However, identifying optimal cycling intervals (e.g., Li<inf>x</inf>Al → Li<inf>y</inf>Al) and atomic-scale mechanisms for driving multi-performance synergy remains challenging. This study employed high-throughput calculations and machine learning to screen Li/Na alloys, focusing on dendrite free and high reversibility. The cycling intervals for alloys (Li-Al, Li-Ga, and Li-In) containing Group 13 elements are cycled in the Li/Na-poor region, those for alloys (Li-Si, Li-Ge, and Na-Sn) containing Group 14 elements in the Li/Na-moderate region, and for alloys (Li-Mg) containing Group 2 element in the Li/Na-rich region. Through machine learning analysis, the atomic-scale mechanisms for achieving multi-performance synergy are a decrease in BCM (Bader charge of alloying element M) for Li alloys and an increase in VPA (volume per atom) for Na alloys. Experimental validation confirms that LiAl is optimal phase for Li-Al alloy, with the best cycling interval in the Li/Na-poor region, both aligning with computational results. These findings highlight the optimization of cycling intervals and atomic-scale mechanisms for improved Li/Na alloy performance, providing valuable guidance for their application in commercial solid-state batteries. © 2025 Elsevier Ltd

### RE081
- ZoteroKey: JT8ZWAG5
- 相关性等级: D
- 发表年份: 2025
- 作者: Hudson, B.G.; Bjorklund, J.L.; Mena Santiago, N.C.; Qu, X.; Santana, J.A.; Mason, S.E.
- 标题: Fundamental insights into cathode stability: linking compositional tuning and local coordination in complex metal oxides under aqueous transformations
- 期刊: Journal of Physical Chemistry C
- DOI: 10.1021/acs.jpcc.5c02972
- 摘要: Compositional tuning of complex metal oxides in Li-ion battery materials influences their performance as well as their end-of-life behavior, in particular, the tendency to release toxic metal cations in aqueous solution. We modeled ternary variants of a parent LiCoO<inf>2</inf>delafossite structure by varying the metal identity and relative amounts. This yielded ten model formulations of Li(A<inf>4/6</inf>B<inf>1/6</inf>C<inf>1/6</inf>)O<inf>2</inf>, where the material is enriched with the A metal and doped with B and C, with Ni, Mn, Co, Fe, Al, V, and Ti as constituent metals. To assess their stability in aqueous conditions, metal release energetics were calculated using a combination of Density Functional Theory calculations and thermodynamics. Metal release in ternary oxides is dictated by subtle variations in the coordination environment of the leaving group. To identify governing chemical features across diverse compositions with varying local coordination environments, we leverage random forest regression and descriptor importance analysis. A key result is that metal–oxygen orbital hybridization, quantified using a projected density-of-states-derived descriptor, H<inf>d/p</inf>, provides a physically grounded measure of interaction strength that governs metal release energetics. This refined perspective goes beyond conventional oxidation state considerations and offers more robust insights for materials science. Finally, we model defect surface-bound O<inf>2</inf>dimer formation as a proxy for reactive oxygen species (ROS) generation. The results show that Ni-rich compositions more readily stabilize spin-polarized O<inf>2</inf>dimers, corroborating experimental reports of an increased ROS-driven biological response. Our results establish a compositional and electronic basis for metal release and surface oxygen reactivity that form a rationale for complex metal oxide design principles. © 2025 American Chemical Society

### RE082
- ZoteroKey: GYRKTC6Q
- 相关性等级: D
- 发表年份: 2024
- 作者: Hulede, I.E.L.; Dwivedi, M.; Venegas, O.; Enayati, S.; Shunmugam, A.S.; Mukherjee, A.
- 标题: Demonstration of person presence detection using 5G synchronization signals on SDR testbed
- 期刊: 
- DOI: 10.1109/MILCOM61039.2024.10773810
- 摘要: The rapid evolution of wireless communications in the Fifth Generation (5G) has seen many practical use cases. One important use case, which is a potential candidate for the Sixth Generation (6G) is sensing and tracking and this holds much promise in the development of Integrated Sensing and Communications (ISAC). This paper focuses on the utilization of the 5G synchronization signal blocks (SSBs) which are emitted periodically to perform detection. Our post-processing involves extracting Channel State Information (CSI) estimates from the In-phase / Quadrature (IQ) samples collected over the air interface from a 5G Base Station (BS) to a User Equipment (UE) and use this data as input into a deep learning model to perform person presence detection. This demonstration provides a complete pipeline showcasing data collection, post-processing, model classification and visualization for person detection. Detection can be achieved for other objects such ground or aerial vehicles etc. but this paper will be focused on person detection. © 2024 IEEE.

### RE083
- ZoteroKey: TD36JYBQ
- 相关性等级: B
- 发表年份: 2025
- 作者: Hussain, S.J.; Liu, T.; Raza, R.; Sun, Q.
- 标题: Theoretical design of high-performance solid-state electrolyte Na3La3Gd1Sm1Cl18
- 期刊: ACS Applied Energy Materials
- DOI: 10.1021/acsaem.5c00529
- 摘要: Leveraging density functional theory, deep potential model, and grand potential phase diagram analysis, we have developed a promising solid-state electrolyte based on sodium chloride, Na<inf>3</inf>La<inf>3</inf>GdSmCl<inf>18</inf> (NLGSC). This material demonstrates outstanding stability in thermal, dynamical, mechanical, and thermodynamic aspects, complemented by a wide band gap of 5.6 eV and excellent ductility with a Pugh’s ratio of 2.30. Importantly, NLGSC achieves a high ionic conductivity of 3.00 mS/cm at 300 K, a low activation energy of 0.24 eV, and a migration barrier of only 0.20 eV along the crystallographic c-axis. Furthermore, it displays a broad electrochemical stability window spanning 0.65 to 3.78 V and superior chemical compatibility with high-voltage cathode materials such as Na<inf>2</inf>FePO<inf>4</inf>F, Na<inf>3</inf>V<inf>2</inf>(PO<inf>4</inf>)<inf>3</inf>, and Na<inf>3</inf>V<inf>2</inf>P<inf>2</inf>O<inf>8</inf>F<inf>3</inf>. These findings establish NLGSC as a promising solid-state electrolyte for Na-ion batteries, further expanding the applications of the recently synthesized chloride superionic conductors [Nature 2023, 616, and 77]. © 2025 American Chemical Society.

### RE084
- ZoteroKey: 782FG64Z
- 相关性等级: A
- 发表年份: 2024
- 作者: Iwasaki, R.; Tanibata, N.; Takeda, H.; Nakayama, M.
- 标题: Universal-neural-network-potential molecular dynamics for lithium metal and garnet-type solid electrolyte interface
- 期刊: Communications Materials
- DOI: 10.1038/s43246-024-00595-0
- 摘要: All-solid-state Li-metal batteries can conceivably improve the safety and extend the driving ranges of electric vehicles. In this regard, the garnet-type solid electrolyte Li<inf>7</inf>La<inf>3</inf>Zr<inf>2</inf>O<inf>12</inf> (LLZ) has garnered considerable attention because of its high Li-ion conductivity and nonreactivity towards molten Li metal. Here, we perform molecular dynamics (MD) simulations using a universal neural network potential (UNNP) to analyse the Li-ion exchange at the LLZ/Li interface at the atomic scale. The UNNP-MD calculations show that Li ions traverse the LLZ/Li interface and that excess Li ions relative to the stoichiometric composition accumulate in an approximately 1 nm-thick zone near the LLZ phase interface, signifying the formation of a space-charge layer. Electronic structural analysis of the UNNP-MD-derived configuration, performed using density functional theory calculations, reveals band bending near the LLZ phase interface and the simultaneous suppression of Li metal reduction. These findings can help expedite the development of rationally designed all-solid-state Li-metal batteries. © The Author(s) 2024.

### RE085
- ZoteroKey: MQY6ZZX2
- 相关性等级: C
- 发表年份: 2025
- 作者: Jadhav, P.; Deshmukh, S.
- 标题: Integrating AI and circular economy principles for sustainable electric vehicle battery management
- 期刊: 
- DOI: 10.1109/CMSS66566.2025.11182485
- 摘要: Electric vehicles (EVs) are increasingly being adopted as a green alternative to decarbonise the transport sector. Central to this revolution is the ongoing innovation in battery technologies, specifically the advanced electrode materials. This review discusses recent progress in cathode and anode materials such as high-nickel layered oxides (e.g., NMC 811), cobalt-free chemistries such as lithium iron phosphate (LFP), and high-capacity anodes such as silicon and lithium metal. The functions of composite and solid-state electrolytes are also investigated with respect to their assistance in increasing safety, energy density, and heat stability. Besides material advancements, the manuscript highlights novel manufacturing methods, including dry electrode formation and additive manufacturing, that enhance performance, scalability, and sustainability. Some of the primary challenges, like interface instability, dendrite growth, and low recyclability, are addressed along with the existing strategies to overcome these. Through the presentation of these advancements, the paper offers an innovative perspective on the future of EV battery design, highlighting the requirement for collaborative strategies combining material science, interface engineering, and scale-up manufacturing to deliver next-generation, high-performance energy storage systems. © 2025 IEEE.

### RE086
- ZoteroKey: Z364S3HI
- 相关性等级: A
- 发表年份: 2025
- 作者: Jalem, R.; Tateyama, Y.; Takada, K.; Yamada, T.; Teshima, K.
- 标题: First-principles study on the interfacial cathode-contact stability and Li diffusivity of N-doped Li6Zr2O7 for all-solid-state Li-ion batteries
- 期刊: Small Methods
- DOI: 10.1002/smtd.202501289
- 摘要: Here, N-doped Li<inf>6</inf>Zr<inf>2</inf>O<inf>7</inf> (LZON) is investigated using first-principles density functional theory (DFT) methods to evaluate its (electro)chemical stability and Li-ion transport properties for its novel design as a practical dual-use Li ionic conductor, both as a cathode-coating layer (CCL) and solid electrolyte (SE) in all-solid-state Li-ion batteries (ASSBs). Thermodynamic free energy calculations showed that LZO, as CCL and SE, is chemically stable versus most known cathode materials. Focusing on LiCoO<inf>2</inf> (LCO) cathode, explicit hetero-interface modeling analysis of the low-energy LCO(104)|LZO(001) interface revealed that LZO can form a strongly adhered and a low-strain contact with LCO. The electronic structure of this interface has LCO-side states (Co-3d, O-2p) occupying the highest occupied states, thereby facilitating a stable cell charging. Climbing-image nudged elastic band calculations results suggested that the LCO(104)|LZO(001) interface also has interface-normal diffusion pathways with low Li ion migration energy. Meanwhile, ab-initio- and machine-learning-based molecular dynamics simulation results confirmed that Li diffusivity in bulk LZO can be greatly enhanced by several orders of magnitude via aliovalent N-doping with Li interstitial addition. For the LCO(104)|LZON(001) interface, the N dopant is determined to energetically prefer the LZON bulk region, the corresponding interface electronic structure that can also facilitate a stable ASSB cell charging. © 2025 The Author(s). Small Methods published by Wiley-VCH GmbH.

### RE087
- ZoteroKey: V32XJETB
- 相关性等级: B
- 发表年份: 2025
- 作者: Jeon, D.W.; Choi, W.; Kang, J.H.; Kim, H.W.; Kang, M.S.; Kim, W.; Lee, H.U.; Ko, H.; Joohyun Kim, P.J.; Cho, S.B.
- 标题: Rational material design of chemically inert oxide anode coating layers for lithium metal and all-solid-state batteries
- 期刊: Applied Surface Science Advances
- DOI: 10.1016/j.apsadv.2025.100842
- 摘要: While many coating materials have been explored to address the compatibility issues between Li anodes and solid-state electrolytes, a fully tailored material has yet to be suggested. Herein, we systematically evaluated potential coating candidate material properties to establish effective guidelines for functional battery material discovery. By performing high-throughput screening with various methodologies, we identified promising coating candidates such as LiTbO<inf>2</inf>, and LiDyO<inf>2</inf>, which exhibit inhibition of Li dendrite growth, non-reactivity, lithiophilicity, and sufficient ionic conductivity. Additionally, instead of directly synthesizing the coating layer from commercialized binary precursors, we experimentally induced the coating layers LiTbO<inf>2</inf> and LiDyO<inf>2</inf> from the binaries within the cell and validated their potential as coatings. Our findings provide a systematic framework for discovering and developing new materials to enhance the performance, safety, and commercial viability of all solid-state batteries. © 2025 The Author(s)

### RE088
- ZoteroKey: PP8WYHZ7
- 相关性等级: C
- 发表年份: 2022
- 作者: Johari, N.S.M.; Jonderian, A.; Jia, S.; Cozea, V.; Yao, E.; Adnan, S.B.R.S.; Ahmad, N.; McCalla, E.
- 标题: High-throughput development of Na2ZnSiO4-based hybrid electrolytes for sodium-ion batteries
- 期刊: Journal of Power Sources
- DOI: 10.1016/j.jpowsour.2022.231706
- 摘要: All-solid sodium-ion batteries are a very attractive technology for large scale applications such as grid storage. Herein, a hybrid solid-state electrolyte (HybSSE) made of halloysite clay-derived Na<inf>2</inf>ZnSiO<inf>4</inf> ceramic and ionic liquid is developed by way of high-throughput methods. This involved making over 700 ceramics in order to both optimize the synthesis and screen 22 different substituents at 8 different substitution levels. This work yielded HybSSE with ionic conductivities as high as 0.453 mS cm−1 at room temperature and 2.27 mS cm−1 at 48 °C. This is an important improvement by a factor of nearly 20 over those reported previously. The improved ionic conductivities now make this HybSSE a viable candidate for quasi-solid Na-ion batteries. Further screening of electronic conductivity shows that dendrite growth within all tested HybSSEs is not expected to be a concern, nor is electrochemical instability on the cathode side. By contrast, all HybSSEs are found to be unstable against sodium metal, with the lowest decomposition potential being 0.8 V vs. Na. Thus, sodium metal anodes are not feasible here without the use of a buffering layer. The results therefore represent important improvements in this class of electrolytes and also guide future research and development. © 2022 Elsevier B.V.

### RE089
- ZoteroKey: 9TRBI3FU
- 相关性等级: C
- 发表年份: 2022
- 作者: Jonderian, A.; Anderson, E.; Peng, R.; Xu, P.; Xia, S.; Cozea, V.; McCalla, E.
- 标题: Suite of high-throughput experiments for screening solid electrolytes for Li batteries
- 期刊: Journal of the Electrochemical Society
- DOI: 10.1149/1945-7111/ac6a15
- 摘要: All-solid lithium batteries are an important technology to achieve safer batteries with potentially longer life. Efforts over the past decade have generated a vast list of candidate solid electrolytes. High-throughput methods have already been useful in this context, but studies have been limited to room temperature ionic conductivities. Although a high ionic conductivity is necessary, this single property is insufficient to ensure function in a solid battery. Herein, a suite of high-throughput methods is introduced where 64 samples are synthesized simultaneously. Herein, we demonstrate for the first time the high-throughput capability of obtaining: (1) ionic conductivities at and above room temperature to extract activation energies, (2) electronic conductivities to evaluate the risk of dendrite growth within the electrolytes, (3) electrochemical stability window, and (4) chemical stability against lithium. Importantly, the stability window is obtained by testing the electrolyte in a composite electrode with conductive carbon, thereby avoiding the overestimations of stability that are rampant in the literature. Each method was validated using two reference materials chosen as they show high contrast for all properties. The results systematically show excellent reproducibility and good agreement with the literature. This suite of techniques provides meaningful properties necessary to evaluate candidate solid electrolytes. © 2022 Electrochemical Society Inc.. All rights reserved.

### RE090
- ZoteroKey: N4HTQVSK
- 相关性等级: A
- 发表年份: 2024
- 作者: Jun, K.; Xiao, Y.; Sun, W.; Byeon, Y.-W.; Kim, H.; Ceder, G.
- 标题: Nitride lithium-ion conductors with enhanced oxidative stability
- 期刊: Journal of the Electrochemical Society
- DOI: 10.1149/1945-7111/ad76db
- 摘要: It is desirable to develop solid electrolytes that have both excellent reductive stability against lithium metal and oxidative stability against high-voltage cathodes. However, no inorganic superionic conductors reported thus far satisfy these criteria. Nitrides exhibit intrinsically superior stability against reduction but are often readily oxidized at voltages as low as 0.6 V. In this article, we investigated all nitride-based compounds to search for materials with improved oxidative stabilities over 2.0 V while retaining their intrinsic stability against Li metal. We found two compounds, LiPN<inf>2</inf> and Li<inf>2</inf>CN<inf>2</inf>, with high oxidative stability > 2.0 V and low vacancy migration energies. Using fine-tuned CHGNet machine-learning interatomic potential, we found that upon introducing aliovalent dopants to introduce vacancies in Li<inf>2</inf>CN<inf>2</inf>, the dopant and vacancy strongly anchor with each other to result in trapped vacancies, which lowers ionic conductivity. In contrast, vacancies and dopants have minimal interactions in LiPN<inf>2</inf>, resulting in a high ionic conductivity. These two compounds were synthesized, but their ionic conductivities were not successfully measured because of the challenges in densification. With improved processing conditions, these compounds may serve as anode-side separators in dual-separator-type all-solid-state batteries or anode buffer layer materials interfaced with lithium metal. © 2024 The Author(s). Published on behalf of The Electrochemical Society by IOP Publishing Limited

### RE091
- ZoteroKey: 2ZPEI9AD
- 相关性等级: A
- 发表年份: 2020
- 作者: Kahle, L.; Marcolongo, A.; Marzari, N.
- 标题: High-throughput computational screening for solid-state Li-ion conductors
- 期刊: Energy & Environmental Science
- DOI: 10.1039/c9ee02457c
- 摘要: We present a computational screening of experimental structural repositories for fast Li-ion conductors, with the goal of finding new candidate materials for application as solid-state electrolytes in next-generation batteries. We start from ∼1400 unique Li-containing materials, of which ∼900 are insulators at the level of density-functional theory. For those, we calculate the diffusion coefficient in a highly automated fashion, using extensive molecular dynamics simulations on a potential energy surface (the recently published pinball model) fitted on first-principles forces. The ∼130 most promising candidates are studied with full first-principles molecular dynamics, including an estimate of the activation barrier for the most diffusive structures. The results of the first-principles simulations of the candidate solid-state electrolytes found are discussed in detail. © 2020 The Royal Society of Chemistry.

### RE092
- ZoteroKey: 5XRKZPNP
- 相关性等级: A
- 发表年份: 2023
- 作者: Kang, S.; Kim, M.; Min, K.
- 标题: Discovery of superionic solid-state electrolyte for Li-ion batteries via machine learning
- 期刊: Journal of Physical Chemistry C
- DOI: 10.1021/acs.jpcc.3c02908
- 摘要: Li-ion solid-state electrolytes (Li-SSEs) hold promise to solve critical issues related to conventional Li-ion batteries (LIBs), such as the flammability of liquid electrolytes and dendrite growth. In this study, we develop a platform involving a high-throughput screening process and machine learning surrogate model for identifying superionic Li-SSEs among 19,480 Li-containing materials. Li-SSE candidates are selected based on the screening criteria, and their ionic conductivities are predicted. For the training database, the ionic conductivities and crystal systems of various inorganic SSEs, such as Na SuperIonic CONductor (NASICON), argyrodite, and halide, are obtained from previous literature. Subsequently, a chemical descriptor (CD), crystal system, and number of atoms are used as machine-readable features. To reduce the uncertainty in the surrogate model, the ensemble method, which considers the two best-performing models, is employed; the mean prediction accuracies are found to be 0.887 and 0.886, respectively. Furthermore, first-principles calculations are conducted to confirm the ionic conductivities of the strong candidates. Finally, three potential superionic Li-SSEs that have not been previously investigated are proposed. We believe that the platform constructed and explored in this work can accelerate the search for Li-SSEs with satisfactory performance at a minimum cost. © 2023 American Chemical Society.

### RE093
- ZoteroKey: NRMG658E
- 相关性等级: D
- 发表年份: 2023
- 作者: Kang, T.; Chen, Y.; Lin, G.; Jin, S.; Li, L.; Sun, H.; Hu, S.; Wu, W.
- 标题: Metal ion recognition sensor based on resistive switching effect
- 期刊: 
- DOI: 10.1109/MEMS49605.2023.10052388
- 摘要: This paper reports a novel metal ion sensor composed of sandwiched Electrolyte-Oxide-Metal (EOM) structure. The EOM devices exhibit obvious resistive switching characteristics when excited by voltage. We test four electrolytes under different SiO2 thicknesses and different electrolyte concentrations to research the resistive switching characteristics of the devices. The experiments show that the silicon oxide films fabricated by Plasma Enhanced Chemical Vapor Deposition can have relatively uniform turn-on voltage characteristics. In addition, we did more than 3000 tests for each electrolyte at 0.1M concentration and made a data set. A Deep Neural Network is constructed to train this data set, and the recognition accuracy reaches 99.6%. This demonstrates the potential of EOM devices in the field of identifying multiple metal ions. © 2023 IEEE.

### RE094
- ZoteroKey: IKIEQADH
- 相关性等级: C
- 发表年份: 2024
- 作者: Kazyak, E.; Garcia-Mendez, R.
- 标题: Recent progress and challenges for manufacturing and operating solid-state batteries for electric vehicles
- 期刊: MRS Bulletin
- DOI: 10.1557/s43577-024-00740-7
- 摘要: Solid-state batteries (SSBs) are expected to play an important role in vehicle electrification within the next decade. Recent advances in materials, interfacial design, and manufacturing have rapidly advanced SSB technologies toward commercialization. Many of these advances have been made possible in part by advanced characterization methods, which elucidated materials properties, interfacial behaviors, and degradation modes and their underlying causes. These insights have informed efforts to advance manufacturing and synthesis approaches and achieve improved performance. To reach widespread adoption, challenges associated with rate capability, reducing or eliminating the need for stack pressure, and high-throughput manufacturing must be addressed. This article summarizes recent progress, current understanding, ongoing challenges, and future needs to accelerate the development of next-generation, high-performance SSBs for electric vehicle applications. In doing so, the importance of scalable and sustainable processing of battery components is emphasized as critical to the maturation and commercial success of SSB technology. Graphical abstract: (Figure presented.). © The Author(s), under exclusive License to the Materials Research Society 2024.

### RE095
- ZoteroKey: VPU4HQ4X
- 相关性等级: D
- 发表年份: 2024
- 作者: Kim, H.; Epting, W.K.; Abernathy, H.W.; Rollett, A.D.; Salvador, P.A.
- 标题: Advantages of ionic conductors over electronic conductors as infiltrates in solid oxide fuel cell cathodes
- 期刊: International Journal of Hydrogen Energy
- DOI: 10.1016/j.ijhydene.2024.02.029
- 摘要: To investigate the difference between ionic and electronic conductors as infiltrates in solid oxide fuel cells (SOFCs), high-throughput and high-performance finite element simulations were carried out on 51 different cathode microstructures. Five cathode backbones, reconstructed from a commercial SOFC, were infiltrated computationally with varying number densities of nanoscale electronically or ionically conducting particles. Local electrochemical quantities were computed within the volumetric meshes that represent the complex 3D microstructural morphologies that include the infiltrated particles. As infiltrates, ionic conductors improve the performance more than electronic conductors. By differentiating transport and reaction pathways originating from backbone phases and infiltrates, we show that new ionic transport pathways opened by the ionically conducting infiltrates are the origin of this difference. These new transport paths redistribute current throughout the cathode, thereby increasing (decreasing) the available local activation (Ohmic) overpotential at triple phase boundaries and rendering them more active than for the case of electronic conductors as infiltrates. These results give us insight to engineering improved electrodes for SOFCs via infiltration with surface active nano-particles. © 2024 The Authors

### RE096
- ZoteroKey: VW3BHLGF
- 相关性等级: A
- 发表年份: 2024
- 作者: Kim, J.H.; Jun, B.; Jang, Y.J.; Choi, S.H.; Choi, S.H.; Cho, S.M.; Kim, Y.-G.; Kim, B.-H.; Lee, S.U.
- 标题: Highly reliable and large-scale simulations of promising argyrodite solid-state electrolytes using a machine-learned moment tensor potential
- 期刊: Nano Energy
- DOI: 10.1016/j.nanoen.2024.109436
- 摘要: The high ionic conductivity of argyrodite makes it an attractive candidate for solid-state electrolytes (SSEs) in all-solid-state Li-ion batteries (ASSBs). Although great effort has been devoted to using ab initio molecular dynamics (AIMD) to evaluate ionic conductivity and elucidate the Li-ion diffusion mechanism of argyrodite-based SSEs, limitations in system size, simulation temperatures, and time associated with AIMD make accurate predictions and analysis of Li-ion diffusion challenging. Here, we present a reliable, large-scale computational approach to realistic simulation of SSEs in the bulk and at the grain boundary (GB) based on moment tensor potentials (MTPs) trained at the van der Waals optB88 level of theory. MTPs enable sufficiently large-scale and long-time simulations that reflect all possible configurational disorder of experimental crystal structures and provide accurate ionic conductivities that are close to values measured experimentally in halogenated Li-argyrodite (Li<inf>6</inf>PS<inf>5</inf>X [X = Cl, Br, I]). Our simulations show that the vibrational motion of a PS<inf>4</inf> polyhedron has a positive effect on ionic conductivity. We also developed an accurate MTP using an active-learning approach to exploring Li-ion diffusion at the GB in polycrystalline SSEs. Simulations of the molecular dynamics of large ∑5100021 (>10,000-atom) GB models reveal that Li-ion accumulation around the GB region retards ionic conductivity and extends into an interior region approximately 20 Å from the GB interface. This work provides a practical approach to realistic large-scale and interfacial GB simulations that are otherwise inaccessible through ab initio calculations by developing accurate machine-learned MTPs. © 2024 Elsevier Ltd

### RE097
- ZoteroKey: GDX7Z5RH
- 相关性等级: A
- 发表年份: 2025
- 作者: Kim, J.-H.; Sun, J.; Kim, J.; Hong, J.-M.; Kang, S.; Jeong, J.; Kim, E.; Park, D.-H.; Jang, J.-S.; Lim, J.-W.; Lee, G.-I.; Min, K.; Park, K.-W.
- 标题: Machine learning-driven discovery of innovative hybrid solid electrolytes for high-performance all-solid-state batteries
- 期刊: Chemical Engineering Journal
- DOI: 10.1016/j.cej.2025.161926
- 摘要: Research has actively focused on polymer/oxide-based hybrid solid electrolytes (HSEs) for next-generation all-solid-state batteries (ASSBs) with high energy densities and excellent safety. To accelerate the commercialization of ASSBs to replace existing lithium-ion batteries (LIBs), new HSE materials with excellent ionic conductivity, electrochemical stability, and the ability to suppress lithium dendrite growth, must be developed. In this study, 61 candidates from 10,368 dual-doped Li<inf>7</inf>La<inf>3</inf>Zr<inf>2</inf>O<inf>12</inf> (LLZO) compositions were screened using machine learning (ML) and density functional theory, to satisfy the fundamental criteria for solid-state electrolytes (SSEs), including a bandgap (E<inf>g</inf>), energy above the convex hull (E<inf>hull</inf>), ionic conductivity, and elastic properties. Among these, five promising dual-doped LLZO candidates are used as fillers to create poly(vinylidene fluoride-co-hexafluoropropylene) (PVDF-HFP)-based HSEs, that demonstrated a superior electrochemical performance compared with that of bare HSEs made with undoped LLZO fillers. Notably, Zn 0.25 and Ti 0.25 mol dual-doped LLZO (Zn-Ti HSE), used as a filler, exhibited the best electrochemical performances with an ionic conductivity of 8.7 × 10−4 S cm−1 at 25 °C and electrochemical stability of ∼4.8 V at 55 °C. Furthermore, LiFePO<inf>4</inf>/HSE/Li ASSBs incorporating the two best-performing Zn-Ti HSE demonstrated a superior initial specific capacity (ISC: 167 mAh g−1 at 0.2C), cycling performance (retention: 91 % at 100 cycles), and rate capability (160 mAh g−1 at 1.0C) compared with those of the bare HSE (ISC: 120 mAh g−1, retention: 82 %, and 55 mAh g−1 at 0.2C). Our findings suggest that an ML-based screening combined with experimental characterization can accelerate the finding of promising SSE materials. © 2025 Elsevier B.V.

### RE098
- ZoteroKey: C5RKRJZR
- 相关性等级: A
- 发表年份: 2024
- 作者: Kim, K.; Adelstein, N.; Dive, A.; Grieder, A.; Kang, S.; Wood, B.C.; Wan, L.F.
- 标题: Probing degradation at solid-state battery interfaces using machine-learning interatomic potential
- 期刊: Energy Storage Materials
- DOI: 10.1016/j.ensm.2024.103842
- 摘要: Solid-state batteries featuring fast ion-conducting solid electrolytes are promising next-generation energy storage technologies, yet challenges remain for practical deployment due to electro-chemo-mechanical instabilities at solid-solid interfaces. These interfaces, which include homogeneous/internal interfaces such as grain boundaries (GBs) and heterogeneous/external interfaces between solid-electrolyte and electrode materials, can impede Li-ion transport, deteriorate performance, and eventually lead to cell failure. Here we leverage large-scale molecular simulations, enabled by validated machine-learning interatomic potentials, to directly probe the onset of interfacial degradation at the garnet Li<inf>7</inf>La<inf>3</inf>Zr<inf>2</inf>O<inf>12</inf> (LLZO) solid-electrolyte/LiCoO<inf>2</inf> (LCO) cathode interface. By surveying different interfacial geometries and compositions, it is found that Li-deficient interfaces can lead to severe interfacial disordering with cation mixing and Co interdiffusion from LCO into LLZO. By contrast, Li-sufficient interfaces are less disordered, although elemental segregation with local ordering is observed. As a consequence of Co interdiffusion, Co-rich regions are formed at the GBs of LLZO due to cation segregation and trapping effects. This behavior is independent of the GB tilting axis, degree of disorder at the GBs, and Co concentration, which implies Co clustering at GBs is a general phenomenon in polycrystalline LLZO and can dictate its overall transport and mechanical properties. Our findings elucidate the underlying fundamental mechanisms that give rise to experimentally observed physicochemical properties and provide guidelines for interface design that can mitigate interfacial degradation and improve cycling performance. © 2024 Elsevier B.V.

### RE099
- ZoteroKey: CN29ZGH6
- 相关性等级: B
- 发表年份: 2022
- 作者: Kim, K.; Dive, A.; Grieder, A.; Adelstein, N.; Kang, S.; Wan, L.F.; Wood, B.C.
- 标题: Flexible machine-learning interatomic potential for simulating structural disordering behavior of Li7La3Zr2O12solid electrolytes
- 期刊: Journal of Chemical Physics
- DOI: 10.1063/5.0090341
- 摘要: Batteries based on solid-state electrolytes, including Li7La3Zr2O12 (LLZO), promise improved safety and increased energy density; however, atomic disorder at grain boundaries and phase boundaries can severely deteriorate their performance. Machine-learning (ML) interatomic potentials offer a uniquely compelling solution for simulating chemical processes, rare events, and phase transitions associated with these complex interfaces by mixing high scalability with quantum-level accuracy, provided that they can be trained to properly address atomic disorder. To this end, we report the construction and validation of an ML potential that is specifically designed to simulate crystalline, disordered, and amorphous LLZO systems across a wide range of conditions. The ML model is based on a neural network algorithm and is trained using ab initio data. Performance tests prove that the developed ML potential can predict accurate structural and vibrational characteristics, elastic properties, and Li diffusivity of LLZO comparable to ab initio simulations. As a demonstration of its applicability to larger systems, we show that the potential can correctly capture grain boundary effects on diffusivity, as well as the thermal transition behavior of LLZO. These examples show that the ML potential enables simulations of transitions between well-defined and disordered structures with quantum-level accuracy at speeds thousands of times faster than ab initio methods. © 2022 Author(s).

### RE100
- ZoteroKey: 9NAUDAX6
- 相关性等级: B
- 发表年份: 2025
- 作者: Kim, S.Y.; Kwon, S.W.; Bashir, M.; Lee, J.S.
- 标题: Predicting dendrite growth in lithium metal batteries through iterative neural networks and voltage embedding
- 期刊: npj Computational Materials
- DOI: 10.1038/s41524-025-01824-x
- 摘要: With lithium-ion energy density nearing its limits, next-generation storage requires an atomic-scale understanding of dendrites and the solid-electrolyte interphase evolution. Conventional simulations remain computationally prohibitive, whereas machine learning typically predicts macroscopic metrics rather than ion dynamics. We present a deep learning framework that couples a one-dimensional convolutional network with iterative training and a physics-based voltage embedding to forecast ion positions, charge distributions, and dendritic morphology over repeated charge and discharge cycles in lithium metal batteries. The model achieves a mean error of 1.53% for atomic positions and reduces computation time from 18 h (molecular dynamics simulation) to 25 min (proposed framework). It preserves redox trends across cycles and reproduces electrolyte-dependent dendrite suppression (Dice similarity coefficient 0.90; mean absolute percentage error < 2%). The approach offers a practical surrogate for time-series atomistic simulation and supports internal-state screening, failure diagnosis, and the design of next-generation systems. © The Author(s) 2025.
