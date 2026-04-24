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

### RE251
- ZoteroKey: PUG6ZZJ7
- 相关性等级: C
- 发表年份: 2023
- 作者: Yi, X.; Guo, Y.; Chi, S.; Pan, S.; Geng, C.; Li, M.; Li, Z.; Lv, W.; Wu, S.; Yang, Q.-H.
- 标题: Surface Li2CO3 mediated phosphorization enables compatible interfaces of composite polymer electrolyte for solid-state lithium batteries
- 期刊: Advanced Functional Materials
- DOI: 10.1002/adfm.202303574
- 摘要: Composite polymer electrolytes (CPEs) are subject to interface incompatibilities due to the space charge layer of ceramic and polymer phases. The intensive dehydrofluorination of poly(vinylidene fluoride-co-hexafluoropropylene) (PVDF-HFP) incorporating Li<inf>7</inf>La<inf>3</inf>Zr<inf>2</inf>O<inf>12</inf> (LLZO) significantly compromises electro-chemo-mechanical properties and compatibilities with electrodes. Herein, this study addresses the challenges by precisely phosphatizing LLZO surfaces through a surface Li<inf>2</inf>CO<inf>3</inf> mediated chemical reaction. The designed neutral chemical environment of LLZO surfaces ensures high air stability and effective suppression of PVDF-HFP dehydrofluorination. This greatly facilitates the uniform distribution of ceramic and polymer phases, and fast interfacial Li+ exchange, establishing high-throughput ion percolation pathways and distinctly enhancing ionic conductivity and transference number. Moreover, the dramatically reduced formation of dehydrofluorination products and an in situ formed interphase layer between phosphatized surface and a Li metal anode stabilize the Li/CPE and cathode/CPE interfaces, which provide a symmetric Li/Li cell and solid-state Li/LiFePO<inf>4</inf> and Li/LiNi<inf>0.8</inf>Co<inf>0.1</inf>Mn<inf>0.1</inf>O<inf>2</inf> cells an exceptional cycling performance at room temperature. This study emphasizes the vital importance of achieving electro-chemo-mechanical compatibilities for CPEs and provides a new waste to wealth route. © 2023 Wiley-VCH GmbH.

### RE252
- ZoteroKey: XU9IYQCM
- 相关性等级: B
- 发表年份: 2024
- 作者: Yoon, S.; Kee, J.; Kim, J.; Min, W.; Kim, D.
- 标题: Data-driven unlocking volume conservation in single-crystal Ni-rich layered oxides
- 期刊: Energy Storage Materials
- DOI: 10.1016/j.ensm.2024.103346
- 摘要: Our study redefines anisotropic lattice variation through volume conservation (VC) in single-crystal (SC) Ni-rich layered oxides to facilitate long-term cycling stability. Data-driven analysis of the correlation heatmap of the five covariate variables and cycling retention enables precise cut-off voltage modulation for high-energy-density Ni-rich cathodes. We establish the anisotropic variation between a and c lattice constants as critical, leading to interfacial microcracks formation in degrading cycling retention. A balanced use of this variation, verified through computational models, Li<inf>1−</inf><inf>x</inf>[Ni<inf>10/12</inf>Co<inf>1/12</inf>Mn<inf>1/12</inf>]O<inf>2</inf> (NCM) and Li<inf>1−</inf><inf>x</inf>[Ni<inf>10/12</inf>Co<inf>1/12</inf>Ti<inf>1/12</inf>]O<inf>2</inf> (NCT), creates a volumetric stress free state at the inflection point. Unfortunately, two-scale challenges, namely macroscopic and local structure lattice misfits, which trigger intragranular microcracks, remain unresolved. Formation energy diagrams show biphasic reaction causing macroscopic lattice misfit based on the lattice direction occurring below x = 0.75 in both cathode models. Its effect can be mitigated by doping Ti into the Ni-rich material. Atomistic misfits of in-plane and out-of-plane directions are observed. Furthermore, MO<inf>2</inf> and LiO<inf>2</inf> slabs anisotropically vary in the complexes for NCM and NCT. Moreover, Ti-doped layered oxide clearly reduces local structural misfits and anisotropy. The proposed VC holds potential as a universal parameter for durable Ni-rich layered oxide fabrication for lithium-ion batteries. © 2024 Elsevier B.V.

### RE253
- ZoteroKey: G6EUK8GR
- 相关性等级: D
- 发表年份: 2021
- 作者: Yoon, Y.; Kim, M.J.; Kim, J.J.
- 标题: Machine learning to electrochemistry: analysis of polymers and halide ions in a copper electrolyte
- 期刊: Electrochimica Acta
- DOI: 10.1016/j.electacta.2021.139424
- 摘要: This study introduces the role of machine learning in improving the electrochemical analyses for the simultaneous quantifications of multiple chemicals. Here, Cu electrolyte containing Cl− and polyethylene glycol as additives was employed as a model analyte. These additives, which are redox-inactive when adsorbed onto the surface of an electrode, significantly affect Cu redox reactions. Conventional analyses cannot reveal the detailed dynamic changes in these additives owing to inherently weak signals and interference between the adsorbates. Thus, this study demonstrates how a combination of electrochemical analyses and neural network-based machine learning can identify and quantify four different additives from a single voltammogram, overcoming the present limitations. Further, instead of simply increasing the amount of data for training, chemical treatment is applied based on an understanding of Cu–adsorbate interactions to improve the performance of machine learning-based analyses. The developed method can also advance the simultaneous electrochemical analyses of other multicomponent systems. © 2021

### RE254
- ZoteroKey: FXMQCPVP
- 相关性等级: A
- 发表年份: 2025
- 作者: You, Y.; Zhang, D.; Wu, Z.; Lü, T.-Y.; Cao, X.; Sun, Y.; Zhu, Z.-Z.; Wu, S.
- 标题: Grain boundary amorphization as a strategy to mitigate lithium dendrite growth in solid-state batteries
- 期刊: Nature Communications
- DOI: 10.1038/s41467-025-59895-9
- 摘要: Solid-state lithium metal batteries using garnet-type Li<inf>7</inf>La<inf>3</inf>Zr<inf>2</inf>O<inf>12</inf> electrolytes hold immense promise for next-generation energy storage, but grain boundary defects promote lithium redistribution and dendrite formation, compromising performance and safety. To address this, we investigate lithium behavior at these boundaries using machine learning potentials and molecular dynamics simulations. Energy minimization drives lithium accumulation or depletion at grain boundaries depending on cavity fraction and local lithium concentration. Crack-like boundary voids facilitate lithium protrusions and dendrites at the electrolyte/negative electrode interface, increasing short-circuit risks. Controlled grain boundary melting achieves selective amorphization while preserving bulk crystallinity. This structural modification slightly reduces ionic conductivity but enhances interfacial electronic and mechanical properties, suppressing lithium aggregation and alleviating interfacial protrusions. In this work, we demonstrate how grain boundary structures govern lithium redistribution dynamics and dendrite formation mechanisms. We further propose targeted grain boundary amorphization as an effective strategy to engineer robust solid-state electrolyte microstructures that improve battery cyclability and safety. © The Author(s) 2025.

### RE255
- ZoteroKey: Z88PPZNR
- 相关性等级: B
- 发表年份: 2019
- 作者: Yu, S.; Park, H.; Siegel, D.J.
- 标题: Thermodynamic assessment of coating materials for solid-state Li, Na, and K batteries
- 期刊: ACS Applied Materials & Interfaces
- DOI: 10.1021/acsami.9b11001
- 摘要: The development of all-solid-state batteries (ASSBs) presents a pathway to enhance the energy density and safety of conventional Li-ion batteries that use liquid electrolytes. However, one of the more promising categories of solid electrolytes (SEs), sulfides, are generally unstable in contact with common electrode materials, resulting in SE decomposition and high interfacial resistance. Recent studies have indicated that the application of coatings can, in some cases, stabilize the electrode/SE interface, reducing the likelihood for harmful interfacial reactions. Here, stable coatings for Li, Na, and K ASSBs are identified. In total, the stability windows for 1112 ternary alkali-metal-based compounds were assessed, including fluorides, chlorides, oxides, sulfides, phosphides, and nitrides. In general, the fluorides and chlorides exhibit the highest oxidative stability, suggesting that they are good choices for stabilizing SE/cathode interfaces. In contrast, sulfides, phosphides, and nitrides exhibit much lower oxidative stabilities, with many of these materials predicted to decompose above 2 V. At the anode/SE interface, nitrides and oxides are predicted to be the most effective coatings, as they are generally the most stable against reductive decomposition. As expected, sulfides and phosphides are the least stable class of materials under reducing conditions. Overall, oxides appear to be the most versatile class of coating materials: several oxides are predicted to exhibit stability windows ranging from 0 to 3 V with respect to Li/Li+, Na/Na+, or K/K+. Examples of promising oxides for stabilizing the SE/anode interface include Li<inf>5</inf>AlO<inf>4</inf>, Li<inf>4</inf>SiO<inf>4</inf>, NaAlO<inf>2</inf>, Na<inf>3</inf>PO<inf>4</inf>, KAlO<inf>2</inf>, and K<inf>3</inf>PO<inf>4</inf>. Similarly, promising compounds for stabilizing the SE/cathode interface include NaPO<inf>3</inf> and KPO<inf>3</inf>. Finally, the possibility for kinetic stabilization suggests that additional ternary oxides (e.g., based on Ga, Nb, Sb, and Ta) may be viable coatings at the SE/cathode interface. © 2019 American Chemical Society.

### RE256
- ZoteroKey: U9ECQIT4
- 相关性等级: B
- 发表年份: 2024
- 作者: Zhang, C.; Calegari Andrade, M.F.; Goldsmith, Z.K.; Raman, A.S.; Li, Y.; Piaggi, P.M.; Wu, X.; Car, R.; Selloni, A.
- 标题: Molecular-scale insights into the electrical double layer at oxide-electrolyte interfaces
- 期刊: Nature Communications
- DOI: 10.1038/s41467-024-54631-1
- 摘要: The electrical double layer (EDL) at metal oxide-electrolyte interfaces critically affects fundamental processes in water splitting, batteries, and corrosion. However, limitations in the microscopic-level understanding of the EDL have been a major bottleneck in controlling these interfacial processes. Herein, we use ab initio-based machine learning potential simulations incorporating long-range electrostatics to unravel the molecular-scale picture of the EDL at the prototypical anatase TiO<inf>2</inf>-electrolyte interface under various pH conditions. Our large-scale simulations, capable of capturing interfacial water dissociation/recombination reactions and electrolytic proton transport, provide unprecedented insights into the detailed structure of the EDL. Moreover, the larger capacitance of the EDL under basic relative to acidic conditions, originating from the higher affinity of the cations for the oxide surface, is found to give rise to distinct charging mechanisms on negative and positive surfaces. Our results are validated by the agreement between the computed EDL capacitance and experimental data. © The Author(s) 2024.

### RE257
- ZoteroKey: HWUPQTHV
- 相关性等级: C
- 发表年份: 2025
- 作者: Zhang, C.; Yu, Z.; Car, R.; Selloni, A.
- 标题: Tuning water dissociation at oxide–electrolyte interfaces with electric fields
- 期刊: Proceedings of the National Academy of Sciences of the United States of America
- DOI: 10.1073/pnas.2505929122
- 摘要: Understanding how electric fields influence water dissociation at heterogeneous interfaces is crucial for controlling interfacial chemical reactions and advancing next-generation energy technologies. Herein, ab initio–based machine learning simulations show that even small electric field changes can significantly alter the water dissociation fraction at planar TiO<inf>2</inf>–electrolyte interfaces. The resulting free energy difference between undissociated and dissociated interfacial water exhibits a linear dependence on the field change with a slope of 1.97 eÅ, which far exceeds the dissociation-induced dipole change of a water molecule. Employing a machine-learned collective variable to investigate the reaction statistics of thousands of water dissociation/recombination events, we find that small electric field changes exert minor effects on individual reaction energy barriers but significantly influence the populations of local configurations associated with initial states that are most favorable for reactions. These findings elucidate the pronounced impact of electric fields on interfacial water dissociation and reveal a mechanism for electric-field-controlled chemical reactions. © © 2025 the Author(s). Published by PNAS.

### RE258
- ZoteroKey: T66PTVBH
- 相关性等级: A
- 发表年份: 2024
- 作者: Zhang, D.; You, Y.; Wu, F.; Cao, X.; Lü, T.-Y.; Sun, Y.; Zhu, Z.-Z.; Wu, S.
- 标题: Exploring the relationship between composition and Li-ion conductivity in the amorphous Li-La-Zr-O system
- 期刊: ACS Materials Letters
- DOI: 10.1021/acsmaterialslett.3c01558
- 摘要: Amorphous Li-La-Zr-O (a-LLZO), a promising candidate for solid electrolytes in all-solid-state Li batteries, demonstrates exceptional dendrite-inhibiting properties. By adjustment of its elemental composition, the Li-ion conductivity of a-LLZO can be modulated. In this study, we developed an interatomic potential function based on machine learning to describe amorphous LLZO systems with varying compositions. The relationship between element ratios and Li-ion conductivity is investigated by utilizing molecular dynamics simulations covering a wide range of spatial and temporal scales. Our results indicate that the degree of aggregation between La-La atoms is more severe than that between Zr-Zr atoms. Maintaining a constant Li content while increasing the level of Zr and reducing the level of La in the amorphous structure can create additional vacancies and promote Li ion diffusion. © 2024 American Chemical Society.

### RE259
- ZoteroKey: EHCJQGK4
- 相关性等级: B
- 发表年份: 2020
- 作者: Zhang, L.; He, B.; Zhao, Q.; Zou, Z.; Chi, S.; Mi, P.; Ye, A.; Li, Y.; Wang, D.; Avdeev, M.; Adams, S.; Shi, S.
- 标题: A database of ionic transport characteristics for over 29 000 inorganic compounds
- 期刊: Advanced Functional Materials
- DOI: 10.1002/adfm.202003087
- 摘要: Transport characteristics of ionic conductors play a key role in the performance of electrochemical devices such as solid-state batteries, solid-oxide fuel cells, and sensors. Despite the significance of the transport characteristics, they have been experimentally measured only for a very small fraction of all inorganic compounds, which limits the technological progress. To address this deficiency, a database containing crystal structure information, ion migration channel connectivity information, and 3D channel maps for over 29 000 inorganic compounds is presented. The database currently contains ionic transport characteristics for all potential cation and anion conductors, including Li+, Na+, K+, Ag+, Cu(2)+, Mg2+, Zn2+, Ca2+, Al3+, F−, and O2−, and this number is growing steadily. The methods used to characterize materials in the database are a combination of structure geometric analysis based on Voronoi decomposition and bond valence site energy (BVSE) calculations, which yield interstitial sites, transport channels, and BVSE activation energy. The computational details are illustrated on several typical compounds. This database is created to accelerate the screening of fast ionic conductors and to accumulate descriptors for machine learning, providing a foundation for large-scale research on ion migration in inorganic materials. © 2020 WILEY-VCH Verlag GmbH & Co. KGaA, Weinheim

### RE260
- ZoteroKey: 6EX5MYHH
- 相关性等级: D
- 发表年份: 2026
- 作者: Zhang, W.; Wang, Y.; Li, W.; Li, Y.; Sun, L.; Zhang, X.
- 标题: Recent progress on multi-scale calculation of perovskite-based proton-conducting electrolytes for proton ceramic fuel cells
- 期刊: Applied Energy
- DOI: 10.1016/j.apenergy.2025.127019
- 摘要: Proton ceramic fuel cells have received much attention as efficient energy conversion technologies due to their relatively mild operating temperature, low cost and excellent performance. Perovskite-type oxides are the core electrolyte materials that affect the efficiency of proton ceramic fuel cells due to the inherent property of allowing proton traversal. In this paper, we provide a systematic review of multi-scale simulations, which can reveal proton absorption and conduction mechanisms from the atomic scale to the macroscopic scale to screen novel electrolyte materials and reveal their constitutive relationships. To accelerate proton conduction, atomic-scale simulations based on first-principles calculations of density-functional theory have provided an important theoretical tool for revealing the proton transport mechanism of perovskite-based proton conductors and optimizing the material design in recent years. The integration of density-functional theory with conventional experiments, molecular dynamics, and machine learning is emphasized, which will accelerate the development process of high-performance electrolytes for proton ceramic fuel cells. Firstly, a major overview of the application of first-principles and molecular dynamics calculations to the study of perovskite-based proton-conducting electrolytes is presented, including the electronic structure and its phase stability, thermodynamic and chemical properties, and the kinetic properties and mechanisms of proton absorption and conduction. The integrated pairing of multi-scale optimization of perovskite-based proton-conducting electrolytes and the use of machine learning and high-throughput screening to optimize the important decisions of candidate materials are also discussed. Some representative examples are given in turn. In particular, the focus is summarized on defect regulation mechanisms, proton migration path resolution, the process of protons crossing grain boundaries, and the prediction of novel materials. The auxiliary relationship between theoretical calculations and experimental characterization is also explored. Finally, from a personal perspective, the current challenges and future directions of computationally driven proton conductor electrolyte materials with multi-scale interconvergence are discussed. © 2025 Elsevier Ltd

### RE261
- ZoteroKey: LLCYGB28
- 相关性等级: A
- 发表年份: 2023
- 作者: Zhang, X.; Luo, C.; Menga, N.; Zhang, H.; Li, Y.; Zhu, S.-P.
- 标题: Pressure and polymer selections for solid-state batteries investigated with high-throughput simulations
- 期刊: Cell Reports Physical Science
- DOI: 10.1016/j.xcrp.2023.101328
- 摘要: Polymer coatings and high mechanical pressure are promising solutions for improving interfacial contact in all-solid-state lithium metal batteries. However, design guidelines for polymer type, thickness, and stack pressure are still missing. In this study, we present a model for mechanics at the interface of polymer-coated solid-state electrolytes in contact with a lithium metal anode, considering lithium creep, polymer viscoelasticity, and pressure-driven electrochemistry. We cover various common polymer coatings, eventually highlighting the dependence of interfacial resistance on stack pressure and coating thickness. A machine learning algorithm with high-throughput calculations is used to optimize the combination of pressure and coating thicknesses. Numerical results are in good agreement with existing experimental evidence. A transition map is derived, which may serve as design guideline in predicting the values of current density, stack pressure, and polymeric thickness able to ensure a steady performance over time. © 2023 The Author(s)

### RE262
- ZoteroKey: 9XQXSP4Z
- 相关性等级: C
- 发表年份: 2022
- 作者: Zhang, Y.; Xie, X.-W.; Wang, X.-H.; Gu, H.; Xing, J.-J.; Guo, B.-K.; Guo, X.-X.
- 标题: High-throughput dynamic modeling of Li migration behaviors in garnet electrolyte
- 期刊: Acta Materialia
- DOI: 10.1016/j.actamat.2021.117476
- 摘要: Showering electrons into Li<inf>6.4</inf>La<inf>3</inf>Zr<inf>1.4</inf>Ta<inf>0.6</inf>O<inf>12</inf> (LLZTO) can create a finite surface charging layer to drive the expulsion of metal lithium out the garnet electrolyte, thanks to high ionic conductivity, low electron conductivity and good thermochemical stability of the ceramic electrolyte. Tantalum distribution within the microstructure may control the lithium migration behaviors, which affects lithium dendrite formation through all-solid-state lithium-ion batteries. In this study, we employ a high-throughput lithium expulsion experiment in a scanning electron microscope to model the Li+ migration behaviors within the garnet microstructure. Ta-rich and Ta-poor zones were found to co-exist within the matrix of LLZTO grains, which was densified by a two-step reactive sintering. By associating the modeling parameters of the parallel lithium expulsion events with their local ionic conductivity, three types of lithium migration processes were categorized and their correlations with the inhomogeneous garnet phase could be revealed. Such dynamic modeling reveals not only the origin of variable conductivity, but also those intra-granular boundaries as easier migration paths and accumulation sites for Li+ than the grain boundaries. Charging and subsequent expulsion turn the garnet surface as an anode in a half-battery, even when the driving electric field varies with the changing conductivity of lithium in the electrolyte. © 2021 Acta Materialia Inc.

### RE263
- ZoteroKey: 95XAQ8KH
- 相关性等级: D
- 发表年份: 2024
- 作者: Zhang, Y.-C.; Hou, M.; Liu, H.-X.; Cao, H.; Deng, L.; Zhu, Y.-F.; Li, Y.-J.; Wang, Z.-B.; Xiao, Y.
- 标题: Phase evolutions of sodium layered oxide cathodes during thermal fluctuations
- 期刊: Chemical Communications
- DOI: 10.1039/d4cc05901h
- 摘要: Layered transition metal oxide (Na<inf>x</inf>TMO<inf>2</inf>) cathodes are considered highly appropriate for the practical applications of sodium-ion batteries (SIBs) owing to their facile synthesis and high theoretical capacity. Generally, the phase evolution behaviors of Na<inf>x</inf>TMO<inf>2</inf> during solid-state reactions at high temperature closely related to their carbon footprint, prime cost, and the eventual electrochemical properties, while the thermal stability in various desodiated states associated with wide temperature fluctuations are extremely prominent to the electrochemical properties and safety of SIB devices. Therefore, in this review, the influences of sintering conditions such as pyrolysis temperature, soaking time, and cooling rates on the phase formation patterns of Na<inf>x</inf>TMO<inf>2</inf> are summarized. The competition between thermodynamics and kinetics during phase growth is extensively discussed. An overview on thermal stability enhancement strategies, such as elemental composition modulations, surface reconstructions, and polyphase symbiosis reported in previous works is provided. Furthermore, phase transition behaviors together with alterations in battery system temperatures under various electro-/chemical environments are discussed. Finally, we prospect the highly efficient preparations and high-heat-resistance designs of Na<inf>x</inf>TMO<inf>2</inf> layered oxides. © The Royal Society of Chemistry 2025.

### RE264
- ZoteroKey: CZSRL94C
- 相关性等级: B
- 发表年份: 2025
- 作者: Zhang, Z.; Lee, J.K.J.; Li, Y.; Zhou, W.; Wu, G.-H.; Lyu, H.; Wan, J.; Chen, H.; Huang, W.; Ye, Y.; Cui, Y.; Schmid, M.F.; Chiu, W.
- 标题: Resolving three-dimensional nanoscale heterogeneities in lithium metal batteries with cryoelectron tomography
- 期刊: Matter
- DOI: 10.1016/j.matt.2025.102266
- 摘要: Current direct observation of sensitive battery materials and interfaces primarily relies on two-dimensional (2D) imaging, leaving out their three-dimensional (3D) relationship. Here, we used cryoelectron tomography (cryo-ET) to visualize the lithium metal anode in 3D at nanometer resolution and cryoelectron microscopy (cryo-EM) to reveal atomic details in local regions. We imaged both freshly prepared and calendar-aged Li metal anodes to reveal the development of LiH in Li dendrites and the Li-LiH interface, as well as the development of the solid-electrolyte interphase (SEI). Using a convolutional neural network-based technique, the 3D arrangement of Li metal, along with nanoscale LiH and Cu heterogeneities in dendrites, was visualized and annotated. In longer-term calendar aging, we observed more substantial LiH growth accompanied by extended SEI growth. Our results show that the growth of LiH and the extended SEI during battery calendar aging are temporally and spatially separate processes. © 2025 Elsevier Inc.

### RE265
- ZoteroKey: 73SDYEZ4
- 相关性等级: B
- 发表年份: 2020
- 作者: Zhao, Y.; Otto, S.-K.; Brandt, N.; Selzer, M.; Nestler, B.
- 标题: Application of random forests in TOF-SIMS data
- 期刊: 
- DOI: 10.1016/j.procs.2020.08.042
- 摘要: Surface analysis techniques are particularly important in the field of materials science, which help researchers to understand the mechanism behind complex chemical reactions and study the properties of different materials. Time-of-flight secondary ion mass spectrometry (ToF-SIMS), a highly sensitive surface analysis technique, allows the reliable determination of various materials. ToF-SIMS spectra of materials are usually enormously complex since typical raw data may include many peaks over large mass-to-charge ratio (m/z) ranges. Hence, the use of data-mining methods in processing ToF-SIMS data is becoming more popular and important. In this study we show that random forests model can be used to automatically classify several different lithium-containing materials and to extract representative peaks from ToF-SIMS spectra of these materials. Our study shows good performance in analyzing spectra of materials with similar and dissimilar compositions, which can provide researchers with the possibility of quick and automatic analysis of ToF-SIMS data. © 2020 The Authors. Published by Elsevier B.V.

### RE266
- ZoteroKey: KH3G69MI
- 相关性等级: A
- 发表年份: 2023
- 作者: Zhao, Y.; Otto, S.-K.; Lombardo, T.; Henss, A.; Koeppe, A.; Selzer, M.; Janek, J.; Nestler, B.
- 标题: Identification of lithium compounds on surfaces of lithium metal anode with machine-learning-assisted analysis of ToF-SIMS spectra
- 期刊: ACS Applied Materials & Interfaces
- DOI: 10.1021/acsami.3c09643
- 摘要: Detailed knowledge about contamination and passivation compounds on the surface of lithium metal anodes (LMAs) is essential to enable their use in all-solid-state batteries (ASSBs). Time-of-flight secondary ion mass spectrometry (ToF-SIMS), a highly surface-sensitive technique, can be used to reliably characterize the surface status of LMAs. However, as ToF-SIMS data are usually highly complex, manual data analysis can be difficult and time-consuming. In this study, machine learning techniques, especially logistic regression (LR), are used to identify the characteristic secondary ions of 5 different pure lithium compounds. Furthermore, these models are applied to the mixture and LMA samples to enable identification of their compositions based on the measured ToF-SIMS spectra. This machine-learning-based analysis approach shows good performance in identifying characteristic ions of the analyzed compounds that fit well with their chemical nature. Moreover, satisfying accuracy in identifying the compositions of unseen new samples is achieved. In addition, the scope and limitations of such a strategy in practical applications are discussed. This work presents a robust analytical method that can assist researchers in simplifying the analysis of the studied lithium compound samples, offering the potential for broader applications in other material systems. © 2023 The Authors. Published by American Chemical Society

### RE267
- ZoteroKey: 2655GVC6
- 相关性等级: A
- 发表年份: 2023
- 作者: Zhou, P.; Zhao, Z.; Sun, K.; Zhao, Q.; Xiao, F.; Fu, Y.; Li, H.-F.
- 标题: Machine learning guided cobalt-doping strategy for solid-state NASICON electrolytes
- 期刊: European Journal of Inorganic Chemistry
- DOI: 10.1002/ejic.202300382
- 摘要: The solid-state battery (SSB) is a promising direction to address the inherent safety problems in commercial batteries and energy storage systems. However, the development of SSBs is still hider of the low ionic conductivity of solid-state electrolytes. Based on a machine learning (ML) method, a cobalt-doping strategy was developed for the Na<inf>3.2</inf>Zr<inf>2</inf>Si<inf>2.2</inf>P<inf>0.8</inf>O<inf>12</inf> (NASICON) compound by training on NASICON-type solid electrolyte data. The cobalt-doping strategy efficiently improves the NASICONs’ ionic conductivity to ~2.63 mS/cm with low activation energy at ~0.245 eV. The grain-boundary ionic conductivity reaches ~11.00 mS/cm without extra densification of the pellet. The NASICON's structures were studied by the Rietveld and the bond-valence methods. The calculations and observed structural transitions confirm that the cobalt-doping strategy promotes the structural transition and adjusts the structure to a better performance state. The doping strategy predicted by the ML model is consistent with our experimental results, providing very useful guidance for improving ionic conductivity of NASICON electrolytes. © 2023 Wiley-VCH GmbH.

### RE268
- ZoteroKey: ES838ZTC
- 相关性等级: A
- 发表年份: 2024
- 作者: Zhou, R.; Luo, K.; Martin, S.W.; An, Q.
- 标题: Insights into lithium sulfide glass electrolyte structures and ionic conductivity via machine learning force field simulations
- 期刊: ACS Applied Materials & Interfaces
- DOI: 10.1021/acsami.4c00618
- 摘要: Sulfide-based solid electrolytes (SEs) are important for advancing all-solid-state batteries (ASSBs), primarily due to their high ionic conductivities and robust mechanical stability. Glassy SEs (GSEs) comprising mixed Si and P glass formers are particularly promising for their synthesis process and their ability to prevent lithium dendrite growth. However, to date, the complexity of their glassy structures hinders a complete understanding of the relationships between their structures and properties. This study introduces a new machine learning force field (ML-FF) tailored for lithium sulfide-based GSEs, enabling the exploration of their structural characteristics, mechanical properties, and lithium ionic conductivities. Using molecular dynamic (MD) simulations with this ML-FF, we explore the glass structures in varying compositions, including binary Li<inf>2</inf>S-SiS<inf>2</inf> and Li<inf>2</inf>S-P<inf>2</inf>S<inf>5</inf> as well as ternary Li<inf>2</inf>S-SiS<inf>2</inf>-P<inf>2</inf>S<inf>5</inf>. Our simulations yielded consistent results in terms of density, elastic modulus, radial distribution functions, and neutron structure factors compared to DFT and experimental work. Our findings reveal distinct local environments for Si and P within these glasses, with most Si atoms in edge-sharing configurations in Li<inf>2</inf>S-SiS<inf>2</inf> and a mix of corner- and edge-sharing tetrahedra in the ternary Li<inf>2</inf>S-SiS<inf>2</inf>-P<inf>2</inf>S<inf>5</inf> composition. For lithium ionic conductivity at 300 K, the 50Li<inf>2</inf>S-50SiS<inf>2</inf> glass displayed the lowest conductivity at 2.1 mS/cm, while the 75Li<inf>2</inf>S-25P<inf>2</inf>S<inf>5</inf> composition exhibited the highest conductivity at 3.6 mS/cm. The ternary glass showed a conductivity of 2.6 mS/cm, sitting between the two. Moreover, an in-depth analysis of lithium ion diffusion over the MD trajectory in the ternary glass demonstrated a significant correlation between diffusion pathways and the rotational dynamics of nearby SiS<inf>4</inf> or PS<inf>4</inf> tetrahedra. The ML-FF developed in this study provides an important tool for exploring a broad spectrum of solid-state and mixed former sulfide-based electrolytes. © 2024 American Chemical Society.

### RE269
- ZoteroKey: 72HEGKTH
- 相关性等级: D
- 发表年份: 2022
- 作者: 
- 标题: 4th international conference on graphene and novel nanomaterials, GNN 2022
- 期刊: 
- DOI: 
- 摘要: The proceedings contain 10 papers. The topics discussed include: development and evaluation of a high temperature and high salinity resistant rheological enhancer for water-based drilling fluids; an amphiphilic polymer as shale inhibitor in water-based drilling fluid; electrospun polyethylene oxide (PEO)-based composite polymeric nanofiber electrolyte for Li-metal battery; characterization of the electric transport properties of black phosphorous back-gated field-effect transistors; statistical numerical investigation of translational-rotational ultrafast image-based dynamic light scattering to measure a bimodal gaussian sample of cylindrical nanoparticles; effect of filament winding process parameters on interlaminar performance for CF/PP thermoplastic composite; recycling of the polymer composite fillers in amino alcohol medium; and composition and pharmacological analysis of loach mucus.

### RE270
- ZoteroKey: S9VBYXTV
- 相关性等级: C
- 发表年份: 2018
- 作者: 
- 标题: Lithium battery chemistry symposium 2018, held at AABC europe 2018
- 期刊: 
- DOI: 
- 摘要: The proceedings contain 78 papers. The topics discussed include: vehicle electrification: is the path to mass market open?; transport regulations for Li-ion batteries and the impact on the automotive market; alternative battery chemistries - developments and challenges; implications of cycle stability of silicon alloy anodes on driving range, costs and business models of electric vehicles; the development of solid state batteries through combinatorial synthesis and high throughput screening; electrolytes and electrode interphases in lithium-ion batteries; silicon-dominant anodes in electromobility chemistries for extreme fast charge capable batteries; and an industrial view on challenges of solid electrolytes for solid state batteries.

### RE271
- ZoteroKey: GHCPZW8G
- 相关性等级: D
- 发表年份: 2014
- 作者: 
- 标题: International conference on vehicle and mechanical engineering and information technology, VMEIT 2014
- 期刊: Applied Mechanics and Materials
- DOI: 
- 摘要: The proceedings contain 1058 papers. The special focus in this conference is on Vehicle and Mechanical Engineering and Information Technology. The topics include: Stretching and chamfering finite element analysis of rotor loose compaction based on DEFORM; viscoelastic circumferential SH wave in graded hollow cylinders; the optimization model for vehicle routing program based on travel time reliability; aerodynamic characteristics and trajectory of projectile with a deflectable nose; the effects of pressure and humidity variations on pressure drop of the draw resistance standard rod; the improved modal analysis of driving shaft for machine tool based on finite element model; the ducted propeller design and hydrodynamic performance analysis; stress analysis of Morse's taper shaft of slewing ring detection device; research on the load balance of helicopter; the numerical simulation of LCM in dual-scale porous fiber medium flow at constant pressure; structural analysis based on coefficient reduced-basis method; stress analysis and optimization design of gantry beam; simulation research on the transient characteristics of permanent magnet synchronous motor based on the SVPWM; dynamic and kinematic analysis and numerical simulation of elbow-bar mechanism in mechanical press; simple combined industrial manipulator for mechanical processing; analysis on the effects of cooling water velocity on temperature rise of motorized spindle; design and research of electromagnetic drive pulley type downhole blowout preventer; finite element analysis for static stiffness of a crankshaft grinding machine tool; study on the influence of air resistance on the mechanical structure based on the theory of elastic-plastic mechanics; research on the influence of oil bulk modulus on performance of the hydraulic system coupling; tip clearance optimization of high speed engine pump based on simulation and experimental verification; dynamics analysis of vehicle rollover test based on SAE J2114; stability analysis of bridge crane hoists; improvement of mine hoisting equipment upgrade; dynamic characteristics of aircraft landing gear; study on the method to simulate the service life of vehicle based on biological population; research on maintenance strategy of coal mining vehicle based on RCM; discussion on 3D print model and technology; research and analysis of the matching calculation of subcompact cooling system; design of globoidal indexing cam mechanism CAD system; height adjustable machine with parallel jaw; the study of blanking frequency effect on the acceleration performance of impact testing machine rotor; valve plate for piston pump cavitation problem with the damp groove structural optimization; effects of tip clearance size on flowfield in a low-speed axial compressor rotor; stress analysis of the press cage in screw press by finite element method; optimization design of engine mounting system; simulation of artificial lighting comfort of cab for high-speed train; atmospheric resistance perturbation analysis of spacecraft orbit; modification of Spalart-Allmaras turbulence model for predicting S825 airfoil aerodynamic performance; stochastic fatigue reliability analysis for torsion shaft of military tracked vehicles; research the influence of part state sliding surface on SMC chattering; three dimensional simulation of the heat dissipation of an automotive radiator based on porous media method; experiment for a parallel hydraulic hybrid terminal tractor; a study on simulation of vibration source excited by engine; cycloid pinwheel planet drive nonlinear meshing stiffness calculation and analysis; research on hydraulic system contamination in different wear stages based on factor analysis; study of the high heels shape characteristics based on the Kansei engineering; research of mining heavy-duty dump truck turning shaft fracture based on workbench; structural optimization of multi-shaft transmission box; research on the key technologies for EMU carbody design CAD system based on pro/toolkit; design of the splitting and taking pest machine; modeling for vehicles' safe driving behavior for pavements damage; the generation of cracks in hydraulic turbine blades and the instances; simulation on the issue of one-dimension elastic stress pulse in SHTB bar; research on supercharging performance of 190 series 6-cylinder gas engine; study of dynamic simulation on driving system and modeling motor for electric drive application of armored vehicles; structure design and mechanical analysis on a large spaceborne flat seam antenna; front axle finite element analysis of low floor bus; experimental research on vibration reduction and life extension of large precision NC machine tool based on particle damping; study on the optimization of bending frequencies of railway vehicle car body; a study on the development status and direction of food machinery; research and match of light truck cab-mount system; characteristic of corrosive damages about aircraft structures in service; analysis on fatigue of hinge sleeve in cubic press based on ANSYS; vibration study on the modal of the control valve; an analytical model for evaluating wind turbine types; research on longitudinal static stability for VFSW tailless configuration UAV; influence of cavity shape on aerodynamic noise by a hybrid LES-FWH method; calculation of fluid flow field and thermal field for air-to-air cooled medium motor; simulation and analysis on the pendulum rod bearing linear mechanism; global optimal design and dynamic validation of an independent double wishbone air suspension using genetic algorithm; the analysis of screening principle and screening machine design based on the particle kinematics; the application of the numerical simulation technology in double-wall air compressor forming parts; a novel multi-block OFDM structure for vehicular communications; study on the sand/dust inject approach in sand/dust test system; the analysis on crash worthiness of frame for cab-over-engine medium bus; numerical calculation of slamming pressure on wet-deck of trimaran; analysis of factors of affecting pump efficiency in low permeability oil field; numerical simulation of flow around a cylinder under different Reynolds number; bar and plate EGR cooler simulation and experimental verification; the motion planning research of bionic worming crawling; research of case-based teaching of electrical and electronic technology; design of an initialization circuit used in phase change memory chip; research of storage failure mechanism on JZX-10M aeronautic sealed relay; review on external system equivalent method of power systems electromagnetic transients simulation; description of semantic web service in wind power plant based on OWL-S; simulation of secondary equipment lightning protection in EHV substation based on ATP; the implemention of a digital SSB modulator based on folding transformation; research of shear force during spent fuel reprocessing shearing process; power distributing network client query methods based on tree structure database; performance simulation of an EM-based iterative receiver for underwater acoustic OFDM system; a design for clock synchronization using CPPLL; design and realization of a full digitalization GMSK modem on FPGA; design of integrated circuit of electronic musical instruments and leakage protection device; automatic regulating system model of thermal power plant based on single loop feedback control; the control system design of current-to-voltage converter circuit based on SCM-PC system; design optimization of a chip-size microchannel heat sink for high power devices; a novel method to fabricate high aspect ratio microcoils; the research of routing algorithm based on DSP routing module in medium-voltage power line communication; the discussion of condition-based maintenance on mine cable.

### RE272
- ZoteroKey: D2IUSRAQ
- 相关性等级: C
- 发表年份: 2014
- 作者: 
- 标题: 2013 3rd international conference on advanced materials and engineering materials 2013, CAMEM 2013
- 期刊: Advanced Materials Research
- DOI: 
- 摘要: The proceedings contain 173 papers. The special focus in this conference is on Advanced Materials and Engineering Materials. The topics include: Synthesis, crystal structure and antibacterial activity of 4-hydroxy-benzaldehyde benzoyl hydrazone; study on scale inhibition performance of modified polyaspartic acid; artificial ceramic metamaterial with meshed grid structure for radome application; research on the adsorption law of the titanium dioxide photocatalyst to the dye; morphology-driven stark shift switching in Ge/Si type-II heterointerfaces; laser-induced copper deposition from solution; the research on re-design of ceramic products; synthesis and characterization of hydroxyapatite powder from natural gypsum rock; thermal class evaluation of glass net used for transformer; molecular dynamics simulation of void structures in vitreous silica; a geometry method for calculating the fiber diameter reduction in melt blowing; a study on application of surfactants in cemented carbides ball milling; novel approach to studying local electrochemical processes inside cavities; ultrasonic-assisted electroless plating of silver nanoparticles on carbon nanotubes; preparation and characterization of polypropylene/MMT nanocomposites; application of smart nanomaterials in rheumatism drug delivery systems; the plasmonic nanostructures applied in the photovoltaic cell; preparation of peg functionalized nanoparticles for drug delivery to cancer cells; curing kinetics analysis and properties researches of cyanate composites; fundamental research of guide sleeves in 3D weaving composites; properties of thermoplastic blends with polypropylene and collagen hydrolizate; characterisation of hand-cast polysiloxane-silica sheet composite; thermal conductivity cyanate ester resin composites filled with boron nitride; morphology and graphitization of the worn surface of C/C composite with rough lamination/smooth lamination/resin carbon as matrix precursor; the application of molecularly imprinted polymers to solid-phase extraction; effect of doping cerium oxide on microwave absorbing properties of polyaniline/Al-alloy foams composite materials; research on application of fractal theory for SiO<inf>2</inf>/UPR granular composites; research on the ignition performances of the titanium composite SCB; effects of milling techniques and calcinations temperature on the composite cathode powder LSCF-SDC carbonate; hybrid fluorescent-magnetic polymeric particles for biomedical applications; synthesis and characterization of an experimental light-curing dental resinous monomer; surface characteristics of Indonesian cortical bone screw; effect of strontium on microstructure and mechanical properties of semi-solid A356 Al alloy; microstructure evolution of nickel aluminum bronze alloy during compression at elevated temperatures; effect of the long natural aging on the precipitation sequence in Al-Mg-Si alloy; study on electrochemical noise of N80 steel in NaCl solution by wavelet analysis and equivalent circuit theory; corrosion behavior of austenitic stainless steel in high sulphate content; influences of H<inf>2</inf>SO<inf>4</inf> and NaCl concentrations on stress corrosion cracking of AISI 304 stainless steel; wear and frictional behaviour of metals; an evaluation of the fire performance of H-section made of ordinary strength structural steels by differences of length; effect of VC addition on microstructure and mechanical properties of ultrafine grained WC-Co alloys; separation of trace heavy metal ions from leaching liquor of low-grade pyrolusite with pyrite and H<inf>2</inf>SO<inf>4</inf>; metallic layer reflectance analysis using design of experiment; the application of starch - sodium alginate composite coating on transparent paper for food packaging; scanning electron microscopic studies of carbonized rice husk and apricot stone; influences of different surface treatments on titanium substrate to HA/TiO<inf>2</inf> bioactive coatings; hydrophilic silica thin film formed using dimethyl silicone oil and ozone; preparation of ion implanted porous silica thin film; deposition time variation analysis on indium tin oxide film; research on the influence of temperature and humidity to asphalt pavement seedless detection technology; numerical simulation of influence of aggregate-mortar interface on fracture toughness of concrete; compressive and tensile strength of two-stage concrete; study of the same curing condition of large volume concrete based on maturity methods; fiber reinforced concrete frame shaking table test; influence of superplasticizer and water cement ratio on rheological characteristics of fresh self-compacting concrete; experimental research on mechanical properties of basalt fiber reinforced reactive powder concrete; load bearing capacity tests of mechanical joining on timber-concrete beam; experimental research on cutting temperature of AISI 1045 in high speed milling process; monitoring welding discontinuities with fuzzy control chart; the cutting residual stress included in the surface integrity; influence of the intermediate annealing on deformation ability of the cold rolled ring; effect on the grinding performance by the different elements of the auxiliary material; design of the face structure of the grinding-driller based on deform-3D; calculation method for interference value in metal joining structure; simulation of HDIs behaviors in the plasma arc cold hearth melting process; numerical study on normal stress distributions in a single-lap adhesive joint; analysis of the sustainable construction concept of the vernacular materials; reinforced round timber joints under static and cyclic loading; productivity analysis of fractured well in tight oil reservoir; research status and development trend of steel-bamboo composite structure; calculation of electron state's change around the corner of spin interference device in the semiconductor; energy assessment for China nuclear waste based on energy harvesting; the research and application based on removable high-precision DC weak current sensor; backward-wave property in left-handed materials; output characteristic analysis of partially shaded back surface of bifacial photovoltaic solar module; impact of spectral irradiance distribution and temperature on concentrator photovoltaic system; research of epsilon-negative material and its electromagnetic shielding effect; simulation of voltage scaling aware mobile battery charge controller sensor on FPGA; LED heat dissipation analysis using composite based cylindrical slug; effects of heat slug shapes on the heat dissipation of high power LED; high power LED heat dissipation comparison analysis via aluminum and copper slug; study on the properties of W-Al<inf>2</inf>O<inf>3</inf> solar energy selective absorbing coating prepared by magnetron sputtering; study on the microstructure of solar selective absorbing coating prepared by magnetron sputtering and lithium mobility in lithium-montmorillonite/poly(ethylene oxide) electrolytes.

### RE273
- ZoteroKey: TUR2V254
- 相关性等级: D
- 发表年份: 2013
- 作者: 
- 标题: 2013 international conference on MEMS and mechanics, MEMSM 2013
- 期刊: Advanced Materials Research
- DOI: 
- 摘要: The proceedings contain 111 papers. The special focus in this conference is on Advanced Materials, Mechatronics, industrial Robotics and Automation, Machine Vision, Sensor Technology, Microelectronic Technology, Integrated Circuit Technology, Measure Control Technologies and Intelligent Systems, Transmission and Control of Fluid, Mechanical Control and Information Processing Technology, Embedded System, Advanced Forming Manufacturing and Equipment, NEMS/MEMS Technology and Equipment, Micro-Electronic Packaging Technology and Equipment, Advanced NC Techniques and Equipment, Power and Fluid Machinery, Energy Machinery and Equipment, Construction Machinery and Equipment, Mechanical Engineering, Industrial Electronics. The topics include: new mortar for clay masonry structures; effect of strain rate on mechanical properties of pure iron; determining of corrosion resistance of alloyed earth plateproduced by new electro deposition method; cross shaped hydroforming process comparing of finite element methodand practical works; iron oxide materials for positive electrodes of lithium and lithium-ion batteries; biomolecule-assisted synthesis of CoS microclusters with well-aligned nanoflakes; fabrication of nanoporous copper electrodes for electrocatalytic oxidation of methanol; time-dependent behavior of high performance fiber-reinforced concrete; photothermal response in semiconducting microcantilevers produced by laser excitation; dynamic analysis of steel and dural drill rods; thermal degradation of epoxy resins containing copper compounds; thermal degradation of hemp treated with guanidine carbonate; numerical simulation of small-scale explosion in dry sand; synthesis of PMMA-b-PS block copolymer by emulsion ATRP and its self-assembly property; nanostructured graphenes and metal oxides for fuel cell and battery applications; formation of polymer brushes with diblock copolymers on a planar surface; experimental study of gas humidity on the dielectric barrier discharge influence; characristics of shape memory composites combined with shape memory alloy and shape memory polymer; an eigenexpansion method in 2D viscoelastic materials; metal flow velocity in an intake port in the process of die casting; integrative analysis of the injection molding process and mechanical behavior of plastic part; characteristics of electrochemical machining passive films on stainless steel S304; experiment study of pulse electrochemical finishing of GCr15 bearing steel; stress intensity factors and weight function for internal surface faults in cylindrical vessels; study of solidus velocity on porosity formation in A201 aluminum alloy castings; the experimental and numerical investigation on the mechanical properties of metallic foil; using the theory of spline function to implement the optimal dispatch for mechanical arm; thermoelastic damping in laminated composite circular microplate resonators; analytic model and FEM characterization of two piezoresistive microphone membrane; research on a wavelet filtering method of the fiber optic gyroscope based on EMD; design optimization of MEMS based LLC tunable resonant converter for power supplies on chip; a novel bidirectional Z-shaped thermally actuated RF MEMS switch for multiple-beam antenna array; microfabrication and characterization of stack coupled inductor coils for magnetic sensors and actuators; MEMS accelerometer design optimization using genetic algorithm; perspective of parallel simulation in mechatronic systems - metal cutting; design and verification of a ''Soft'' eFPGA using new method; designing and performance assessment for sensor color interpolation; a research on x-trans patterned CMOS; efficient color configurations for sensors; a soft decision making model for detail preservation; optimal bit plane arrangement for image size-performance tradeoff; electromechanical properties of vertically aligned carbon nanotube; embedded system for detection, recognition and classification of traffic signs; design and research of low-energy consumption sensor nodes in a smart-scene system; design and manufacture of ultra-small chip power inductor; experimental investigations upon the electrical resistance of microcontacts; fault current limiter based on series voltage source inverter; design of a total monitoring system for air drilling process; finite element analysis of rubber sealing ring resilience behavior; determination of attack angle and tilt angle of a cutting pick; methodology for determining the propagation speed of the hydraulic shock in the pipes; shape optimization of 3D mechanical systems using metamodels; numerical simulation of dust dispersion in 5 L vessel; process design of composite concrete for CNC machine tool bed; green redesign of CKA6150 numerical control lathe; large deflection analysis of non-hinged arch; virtual health monitoring system for wing structure; rigid body motion conversion due to collision; optimal control of the rotor system motion; parameters and applications of noise-gates; a summary of research on the Linux operating system; a new method of time series piecewise linear representation; pulse exposure timing control mechanism of X-Ray machine; detection of the network intrusion under IPV6; a new type of function projective synchronization of nonautonomous chaotic system; the geomagnetic chart's drawing based on normal kriging method; research on Siemens PLC pulse control and a floorplanning algorithm with minimum total length wires.

### RE274
- ZoteroKey: LN2N7ZNK
- 相关性等级: C
- 发表年份: 2013
- 作者: 
- 标题: 2012 international conference on advanced materials engineering and technology, ICAMET 2012
- 期刊: Advanced Materials Research
- DOI: 
- 摘要: The proceedings contain 201 papers. The special focus in this conference is on Advanced Materials Engineering and Technology. The topics include: Preparation and possible agricultural applications of polymer hydrogel composite as soil conditioner; structural study on lithium-barium borophosphate glasses using infrared and raman spectroscopy; application of biological-based antifungal agent for controlling the growth of wood decaying fungi of rubberwood; the effect of ultrasonic treatment and gamma radiation on the thermal conductivity of TPNR hybrid nanocomposites; mixed photocatalyst for sustainable concrete construction; utilization of raw gypsum as hydrated filler in bagasse particleboard bonded with a formaldehyde-free epoxidized natural rubber adhesive; comparing the seismic performance of beam-column joints with and without SFRC when subjected to cyclic loading; the impact of mechanical vibration on the hardening of metallic surface; the carbon black sonofication effects on vulcanisate properties of natural rubber; mechanical properties of engineered cementitious composite with palm oil fuel ash as a supplementary binder; effect of different olive stone particle size on the yield and surface area of activated carbon production; a study of fe-based composite coating fabricated by the self-propagating high temperature synthesis; characteristics of treated palm oil fuel ash and its effects on properties of high strength concrete; synthesis of nano-structured Ni-Co-Al hydrotalcites and derived mixed oxides; dimensional effect on DIBL in silicon nanowire transistors; method of search and rescue in dipterocarp forest using GPS technology; ionic conductivity and dielectric properties of plasticized polyacrylonitrile based solid polymer electrolyte films; investigation of vanadium oxide thin film deposited by sputtering for electrochromic applications; effect of modified natural rubber on properties of thermoplastic natural rubber based on Co-polyamide blends; shrinkage characteristics of green engineered cementitious composites with varying palm oil fuel ash contents and water-binder ratios; fusion bonding of carbon fiber reinforced epoxy laminates; effects of feeding angles and cutting speeds of a mower knife with serrated edges on the pulverization of sweet potato vines; the role of silica fume in the adhesion of concrete restoration systems; optimization of material removal rate in EDM using Taguchi method; rheological properties of zirconia toughened alumina powder for ceramic injection molding; the study of the surface morphology of PVDF/MgO nanocomposites thin films; optical properties and antibacterial bioactivity of ZnO nanopowder annealed in different ambient; evaluation of silica fume effect on compressive strength of structural lightweight concrete containing LECA as lightweight aggregate; improvement of hydrophobicity of urea modified tapioca starch film with lignin for slow release fertilizer; quantitative evaluation of the relationship between tensile crack and shear movement in concrete beams; an overview current application of artificial neural network in concrete; numerical and experimental studies on extrusion of fan-shaped shell of magnesium alloy; viscosity effect on piezoelectric actuated nozzle in generating micro droplet; parameter optimerization for photo polymerization of microstereolithography; characterization of titanium dioxide nanopowder synthesized by sol gel grinding method; isolation and characterization of cellulose producing bacterial strain from orange pulp; evaluation on the thermal conductivity of sand-cement blocks with kenaf fiber; char strength of wool fibre reinforced epoxy-based intumescent coatings (FRIC); preparation and characterization of rice husk powder incorporated natural rubber latex foam; effect of ball milling parameters on the synthesization of carbon nanotube aluminium nano composite; low temperature catalytic steam gasification of waste palm trunk by pottasium carbonate supported on perovskite oxide; experimental investigation on the shear behaviour of concrete beams reinforced with GFRP reinforcement bars; quality evaluation of cold embossed hole based on profile measurement technique; the effect of pH on zinc phosphate coating morphology and its corrosion resistance on mild steel; development of lubricants evaluation for different friction laws by using rigid-plastic finite element method; energy absorption characteristics of interface modified GFRP laminates under low velocity impact; effect of post-heated concrete cylinders repaired with CFRP reinforcement; study on performance and characteristic of microorganisms in a waste-to-energy system; study of cold rotary forming by using rigid-plastic finite element method; the evaluation of high calcium green polymeric concrete; effect of blockage size on pipe vibration; review of extraction of silica from agricultural wastes using acid leaching treatment; study on milling periods on the iron mill scale particle size and properties; potential application of palm ash as a raw materials in production of green glass; experimental of wood gasification in suction biomass gasifier and fabrication of nanowire using ash trimming technique.
