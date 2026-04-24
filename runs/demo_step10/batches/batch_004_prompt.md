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

### RE151
- ZoteroKey: E9RC3J4U
- 相关性等级: D
- 发表年份: 2020
- 作者: Nie, J.; Yuan, L.; Wen, W.; Duan, R.; Shi, B.; Zhao, Z.
- 标题: Communication-independent power balance control for solid state transformer interfaced multiple power conversion systems
- 期刊: IEEE Transactions on Power Electronics
- DOI: 10.1109/TPEL.2019.2936109
- 摘要: A coordinated power balance control strategy independent of communication is proposed in this article, which includes autonomous modes transition control methods for photovoltaic converter, battery energy storage system and their cooperation with solid state transformer. The synthesized multiple power conversion systems contain an internal dc point-of-common coupling (PCC) and an external ac PCC, which form a dc microgrid and an ac microgrid, respectively. In grid-connected mode, the system is able to operate in power regulation pattern corresponding to grid-side response, or secondary dc bus voltage regulation pattern corresponding to local loads response, and switch between them on demand. Grid-connected and islanded/standalone modes can be transferred seamlessly, without the need of control structure reconfiguration through communication links. Moreover, control-related real-time communication is no longer necessary in this scheme, thus improving the reliability and reducing the total costs accordingly. Experimental results are provided to validate the effectiveness of the proposed control scheme. © 1986-2012 IEEE.

### RE152
- ZoteroKey: QT4KDZ47
- 相关性等级: B
- 发表年份: 2025
- 作者: Niu, Z.; Zhou, Z.; Perrenot, P.; Villevieille, C.; Zhao, W.; Cai, Q.; Pinfield, V.J.; Wang, Y.
- 标题: Seeing the middle: reconstructing 3D internal electrode microstructures from low-resolution surfaces with generative diffusion artificial intelligence
- 期刊: Small Science
- DOI: 10.1002/smsc.202500414
- 摘要: Characterizing the 3D complex energy materials interface is critical to understand the correlative relationship between performance, degradation, and structures. Unfortunately, the resolution of microscopy and image acquisition speed are limited by the nature of the hardware, causing high-throughput characterization of energy materials to be prohibitive. Herein, REMind, a generative diffusion artificial intelligence model for fast and accurate reconstruction of electrode microstructures via focused ion beam-scanning electron microscopy, is presented. REMind can generate high-resolution internal microstructures between two low-resolution surfaces after training on sufficient high-resolution microstructures, enabling larger milling thickness between slices while keeping high-fidelity imaging. REMind is first demonstrated for reconstructing solid oxide fuel cell (SOFC) anode microstructures. REMind resolves relevant multi-scale structures with low pixel-wise reconstruction error (<10%) and quantifies the generated uncertainty by calculating the generated entropy. Additionally, a multi-scale multi-physics SOFC model is employed to further quantify the reconstructed error regarding the electrochemical performance, i.e., operating current density versus overpotential. REMind shows good transferability, as proven by its ability to reconstruct other energy materials, including catalyst layers of proton exchange membrane fuel cells and solid-state battery composite electrodes, demonstrating the potential for REMind to be used as a general-purpose platform for broad development of energy technology. © 2025 The Author(s). Small Science published by Wiley-VCH GmbH.

### RE153
- ZoteroKey: VLIPMQ6G
- 相关性等级: B
- 发表年份: 2021
- 作者: Nolan, A.M.; Wachsman, E.D.; Mo, Y.
- 标题: Computation-guided discovery of coating materials to stabilize the interface between lithium garnet solid electrolyte and high-energy cathodes for all-solid-state lithium batteries
- 期刊: Energy Storage Materials
- DOI: 10.1016/j.ensm.2021.06.027
- 摘要: All-solid-state batteries with a lithium metal anode, enabled by lithium garnet solid electrolytes such as Li<inf>7</inf>La<inf>3</inf>Zr<inf>2</inf>O<inf>12</inf> (LLZO), are a promising next-generation energy-storage technology. The further development of all-solid-state battery requires the integration of high-energy cathodes such as LiNi<inf>1-x-y</inf>Mn<inf>x</inf>Co<inf>y</inf>O<inf>2</inf> (NMC) with the garnet solid electrolyte with stable and low-resistance interfaces, which requires a coating layer to stabilize the interface during high-temperature sintering and electrochemical cycling. In order to guide the future development of interfacial coatings, we perform high-throughput thermodynamic analyses based on first-principles computation to investigate the stability of LLZO garnet and high-energy NMC cathodes with a wide range of materials chemistries. Our study reveals the factors governing the materials stability with LLZO garnet and NMC cathodes, and identifies the mechanisms of good coating layers stable with LLZO and NMC. In addition to classifying known coating layers, our study provides detailed guiding charts and multiple new materials systems as promising coatings for stabilizing LLZO[sbnd]NMC interfaces to enable high-energy-density garnet-based all-solid-state batteries. Our demonstrated computation scheme and high-throughput analyses are generally applicable to investigate and screen coating materials for stabilizing interfaces in energy-related applications. © 2021 Elsevier B.V.

### RE154
- ZoteroKey: UJIJI2F4
- 相关性等级: D
- 发表年份: 2022
- 作者: Onen, M.; Li, J.; Yildiz, B.; del Alamo, J.A.
- 标题: Dynamics of PSG-based nanosecond protonic programmable resistors for analog deep learning
- 期刊: 
- DOI: 10.1109/IEDM45625.2022.10019365
- 摘要: We study the dynamics of a new class of three-terminal programmable resistors based on proton intercalation into a metal oxide channel using PSG as electrolyte for energy-efficient analog deep-learning hardware accelerators. These CMOS- and BEOL-compatible nanoscale devices exhibit excellent characteristics in terms of high operation speed (5 ns/pulse), high energy efficiency (fJ/pulse), many (1000) nonvolatile conductance states across a large dynamic range (10×), linear and symmetric modulation, and high endurance [1]. This work presents the first real-time study of the dynamics of these devices evidencing impulse-like non-volatile conductance modulation with nanosecond-range pulses without any visible equilibration dynamics. Our study also reveals that the bottleneck to channel conductance modulation is proton transfer across the PSG/WO3 interface and not proton transport across the PSG. © 2022 IEEE.

### RE155
- ZoteroKey: YH6YU432
- 相关性等级: A
- 发表年份: 2024
- 作者: Ou, Y.; Ikeda, Y.; Scholz, L.; Divinski, S.; Fritzen, F.; Grabowski, B.
- 标题: Atomistic modeling of bulk and grain boundary diffusion in solid electrolyte Li6PS5Cl using machine-learning interatomic potentials
- 期刊: Physical Review Materials
- DOI: 10.1103/PhysRevMaterials.8.115407
- 摘要: Li<inf>6</inf>PS<inf>5</inf>Cl is a promising candidate for the solid electrolyte in all-solid-state Li-ion batteries due to its high ionic conductivity. In applications, this material is in a polycrystalline state with grain boundaries (GBs) that can affect ionic conductivity. While atomistic modeling provides valuable information on the impact of GBs on Li diffusion, such studies face either high computational cost (when using ab initio methods) or accuracy limitations (when using classical potentials) as challenges. Here, we develop a quality-level-based active learning scheme for efficient and systematic development of ab initio-based machine-learning interatomic potentials, specifically moment tensor potentials (MTPs), for large-scale, long-time, and high-accuracy simulations of complex atomic structures and diffusion mechanisms as encountered in solid electrolytes. Based on this scheme, we obtain MTPs for Li<inf>6</inf>PS<inf>5</inf>Cl and investigate two tilt GBs, ς3(11¯2)[110] and ς3(1¯11)[110], and one twist GB, ς5(001)[001]. All three GBs exhibit low formation energies of less than 20 meV/Å2, indicating their high stability in polycrystalline Li6PS5Cl. Using the MTPs, diffusion coefficients of the anion-ordered and anion-disordered bulk, as well as the three GBs, are obtained from molecular dynamics simulations of atomistic models with more than 16000 atoms for 5 ns. At 300 K, the GB diffusion coefficients fall between the ones of the anion-ordered bulk structure (1.2×10-9cm2/s, corresponding to ionic conductivity about 0.2 mS/cm) and the anion-disordered bulk structure (50% Cl/S-anion disorder; 2.2×10-7cm2/s, about 29.8 mS/cm) of Li<inf>6</inf>PS<inf>5</inf>Cl. Experimental data fall between the Arrhenius-extrapolated diffusion coefficients of the investigated atomic structures, supporting our quantitative in silico predictions. © 2024 American Physical Society.

### RE156
- ZoteroKey: I8R58TLH
- 相关性等级: D
- 发表年份: 2008
- 作者: Pal, S.; Kim, M.J.; Choo, J.; Kang, S.H.; Lee, K.-H.; Song, J.M.
- 标题: Quantitation of ultraviolet-induced single-strand breaks using oligonucleotide chip
- 期刊: Analytica Chimica Acta
- DOI: 10.1016/j.aca.2008.05.069
- 摘要: A simple, accurate and robust methodology was established for the direct quantification of ultraviolet (UV)-induced single-strand break (SSB) using oligonucleotide chip. Oligonucleotide chips were fabricated by covalently anchoring the fluorescent-labeled ssDNAs onto silicon dioxide chip surfaces. Assuming that the possibility of more than one UV-induced SSB to be generated in a small oligonucleotide is extremely low, SSB formation was investigated quantifying the endpoint probe density by fluorescence measurement upon UV irradiation. The SSB yields obtained based on the highly sensitive laser-induced fluorometric determination of fluorophore-labeled oligonucleotides were found to coincide well with that predicted from a theoretical extrapolation of the results obtained for plasmid DNAs using conventional agarose gel electrophoresis. The developed method has the potential to serve as a high throughput, sample-thrifty, and time saving tool to realize more realistic, and direct quantification of radiation and chemical-induced strand breaks. It will be especially useful for determining the frequency of SSBs or lesions convertible to SSBs by specific cleaving reagents or enzymes. © 2008 Elsevier B.V. All rights reserved.

### RE157
- ZoteroKey: VGGCQU7S
- 相关性等级: C
- 发表年份: 2025
- 作者: Pan, J.; Shu, T.; Zhang, Y.; Qiu, X.
- 标题: Development and applications of polymer electrolytes in flexible solid-state energy storage devices
- 期刊: Journal of the Electrochemical Society
- DOI: 10.1149/1945-7111/ae08ee
- 摘要: Against the backdrop of swiftly evolving flexible electronics and wearable device technologies, polymer electrolytes are increasingly recognized as pivotal materials for safe and high-performance solid-state battery systems. This review systematically summarizes the recent progress in solvent-free polymer electrolytes, gel polymer electrolytes, and composite polymer electrolytes, focusing on their ion conduction mechanisms, performance optimization strategies, and applications in flexible energy storage systems. The unique advantages of polymer electrolytes, such as high safety, flexibility, and processability, are highlighted, along with critical challenges in ionic conductivity, mechanical strength, and interface compatibility. Emerging applications in supercapacitors, wearable electronics, and medical devices are discussed, emphasizing the importance of multi-scale structural design and interdisciplinary innovation. Future perspectives include the integration of dynamic bionic design, in situ characterization, 3D printing, and artificial intelligence-driven material screening to address current bottlenecks, paving the way for next-generation flexible energy storage technologies. © 2025 The Electrochemical Society (“ECS”). Published on behalf of ECS by IOP Publishing Limited. All rights, including for text and data mining, AI training, and similar technologies, are reserved.

### RE158
- ZoteroKey: 69D7BBJ5
- 相关性等级: D
- 发表年份: 2025
- 作者: Pandey, H.; Gupta, N.K.; Ghosh, S.K.
- 标题: Thermo-structural optimization of air-cooling battery thermoregulation system using surrogate modelling and NSGA-II
- 期刊: Thermal Science and Engineering Progress
- DOI: 10.1016/j.tsep.2025.103270
- 摘要: The present work investigates an efficient air-cooling system based on simultaneous thermo-structural optimization using numerical and surrogate-based evolutionary modelling techniques. The electro-thermal model of a lithium titanate oxide battery has been coupled with the dynamics model of an electric vehicle subjected to a realistic drive cycle. Multi-objective optimization of thermo-structural parameters has been carried out using NSGA-II considering average battery temperature, temperature gradient, pressure loss, and packaging efficiency as the performance parameters. Natural convection cooling proved inadequate for battery thermal management as the average battery temperature exceeded 45 °C at the end of the simulated drive cycle. Polynomial-based regression equations were formulated using response surface methodology with an R2 value exceeding 0.966 for reliable prediction of the performance parameters. The optimized air-cooling system achieved an average battery temperature of 38.37 °C, a temperature gradient of 4.77 °C, a pressure loss of 12.08 Pa, and a packaging efficiency of 62.41 %. The proposed air-cooling system resulted in a reduction of about 16.4 % in the average battery temperature and 14.57 % in the maximum battery temperature relative to the natural convection cooling of the battery pack. The present study proposes coupling surrogate and genetic evolutionary models to optimize the thermo-structural parameters of the battery thermoregulation system while considering the dynamic power requirements of electric vehicles. © 2025 Elsevier Ltd

### RE159
- ZoteroKey: HXL6ZDIM
- 相关性等级: A
- 发表年份: 2024
- 作者: Parejiya, A.; Dixit, M.; Essehli, R.; Amin, R.; Belharouak, I.
- 标题: Unleashing the potential of NASICON materials for solid-state batteries
- 期刊: JOM
- DOI: 10.1007/s11837-023-06291-7
- 摘要: Solid-state batteries (SSBs) represent a transformative technology with the potential to redefine energy storage in various applications, including portable electronics, electric vehicles, and renewable energy systems. However, the intricate interplay of materials and interfaces within SSBs poses significant challenges in realizing their full potential. In this perspective, we highlight the potential of integration of NASICON (Sodium Superionic Conductor) materials into SSB architectures to address compatibility issues and enhance overall performance. We also showcase that, by employing machine learning techniques and a data-driven approach, structure-function relationships governing NASICON materials’ ionic conductivity can be perceived. This eliminates the need for computationally intensive first-principles calculations and offers insights into the mechanism of improving ion transport. Our findings highlight the promise of NASICON-type materials in overcoming chemical, mechanical, and electrochemical disparities at interfaces and interphases, offering a promising path forward for the development of high-performance SSBs. © The Minerals, Metals & Materials Society 2023.

### RE160
- ZoteroKey: N5K4RLGL
- 相关性等级: D
- 发表年份: 2021
- 作者: Pathi, B.R.; Jena, S.; Panda, M.
- 标题: Evaluation of microstructural properties in sand–sulphur–bitumen (SSB) mixes
- 期刊: Road Materials and Pavement Design
- DOI: 10.1080/14680629.2019.1642945
- 摘要: The sand–sulphur–bitumen (SSB) mixes may prove to be a promising solution for locations where sands are available in plenty while natural stone resources are scanty. This paper is an attempt to study the microstructural characteristics of SSB mixes which normally have much higher air void content as compared with the conventional bituminous mixes. In this paper, the air void characteristics of SSB mixes were studied with the help of X-Ray micro computed tomography coupled with high-end image processing tools. Two methods namely flux-based algorithm and pore centroid method were implemented for the determination of tortuosity, which is linked to microstructural characteristics of the mixes. An expression for the prediction of tortuosity was developed to establish a relationship between various air void characteristics and tortuosity. Seventeen different types of SSB mix specimens having variable air void contents were prepared and their air void characteristics were considered for model development using Artificial Neural Network. Sensitivity analysis of the resulting model indicated the significance of each microstructural property related to tortuosity. It was observed that the connected air voids and specific surface have significant influences on tortuosity of the SSB mixes. © 2019 Informa UK Limited, trading as Taylor & Francis Group.

### RE161
- ZoteroKey: LIUSRTRR
- 相关性等级: B
- 发表年份: 2020
- 作者: Paul, T.
- 标题: Modeling of the impedance data of gadolinia doped ceria based actuators: a distribution function of relaxation times and machine learning approach
- 期刊: Journal of Physics D: Applied Physics
- DOI: 10.1088/1361-6463/ab9c68
- 摘要: Gadolinia-doped ceria is one of the most extensively examined oxide ion conductors to exhibit large nonclassical electrostriction. The electromechanical response depends on the grain and grain boundaries which can be probed using electrochemical impedance spectroscopy. In this study, we have modeled the impedance spectra from buckled and free standing gadolinia doped ceria (Gd0.2Ce0.8O1.9) membrane in Al/Ti/Gd0.2Ce0.8O1.9/Ti/Al electromechanical device, at different AC excitation voltages (2, 4, 6, 8 and 10 V), and starting from room temperature to 100 °C. The analysis of impedance spectrum is commonly done by equivalent circuit modeling to obtain the resistors (R) and capacitors (C). However, to overcome the inherent problems like non-uniqueness, over fitting, presently different approaches have been chosen such as impedance spectroscopy genetic programming (ISGP) and artificial neural networks (ANNs). ISGP finds an analytic form of the distribution function of relaxation times (DFRTs) using impedance spectra. The DFRT analysis reveals that the grain boundary capacitance for the membrane ∼10-8-10-9 F decreases with increasing temperature and excitation voltages. Besides, neural networks, which are optimized by Bayesian regularization, simulate both the real and imaginary parts of impedance following the pattern of experimental data up to several Hz. The DFRT analysis on this simulated impedance data shows an effect of grain boundaries. Indeed, ANNs as optimized by Levenberg-Marquardt method, can estimate the R and C's for present system with maximum relative errors of 24% and 22%, respectively. © 2020 IOP Publishing Ltd.

### RE162
- ZoteroKey: M9FH5E83
- 相关性等级: B
- 发表年份: 2018
- 作者: Paul, T.; Ghosh, A.
- 标题: Structure and electrical conductivity of Ta doped La 2 Mo 2 O 9 oxide ion conductors
- 期刊: Journal of Applied Physics
- DOI: 10.1063/1.5051086
- 摘要: In this work, we have investigated the crystal structure, thermal, vibrational, microstructural, and electrical properties of Ta doped La <inf>2</inf> Mo <inf>2</inf> O <inf>9</inf> oxide ion conductors. The Rietveld refinements on the X-ray diffraction patterns confirm the α phase similar to that of undoped La <inf>2</inf> Mo <inf>2</inf> O <inf>9</inf> at room temperature. α → β phase transition is confirmed by the differential scanning calorimetry analysis. The microcrystalline samples have grain sizes ∼10 μm along with well-defined grain boundaries. The infrared and Raman spectra mainly consist of MoO <inf>4</inf> bands. The electrical conductivity of the highly dense pellets was analyzed by the impedance spectroscopy genetic programming method coupled with distribution function of relaxation times (DFRTs). Each DFRT consists of three main peaks conferring bulk, ionic, and electronic contributions of the grain boundary. The higher oxide ion conductivity in the β phase is identified due to the electronic contribution of the grain boundary for the samples. The capacitance for bulk and ionic parts of the grain boundary are almost temperature independent, whereas the electronic contribution varies turbulently. The incorporation reaction suggests that the sample with 5 wt. % Ta has the maximum oxide ion conductivity, which is further verified by the resistances obtained from the DFRT analysis. © 2018 Author(s).

### RE163
- ZoteroKey: U8HDWFFV
- 相关性等级: B
- 发表年份: 2021
- 作者: Paul, T.; Tsur, Y.
- 标题: Influence of isovalent ‘w’ substitutions on the structure and electrical properties of la2mo2o9 electrolyte for intermediate-temperature solid oxide fuel cells
- 期刊: Ceramics
- DOI: 10.3390/ceramics4030037
- 摘要: Lanthanum molybdenum oxide (La<inf>2</inf>Mo<inf>2</inf>O<inf>9</inf>, LAMOX)-based ion conductors have been used as potential electrolytes for solid oxide fuel cells. The parent compound La<inf>2</inf>Mo<inf>2</inf>O<inf>9</inf> undergoes a structural phase transition from monoclinic (P2<inf>1</inf> ) to cubic (P2<inf>1</inf>3) at 580◦C, with an enhancement in oxide ion conductivity. The cubic phase is of interest because it is beneficial for oxide ion conduction. In search of alternative candidates with a similar structure that might have a stable cubic phase at lower temperatures, we have studied the variations of the crystal structure and ionic conductivity for 25, 50, 62.5 and 75 mol% W substitutions at the Mo site using high-temperature X-ray diffraction, dilatometry, and impedance spectroscopy. Highly dense ceramic samples have been synthesized by solid-state reaction in a two-step sintering process. Low-angle X-ray diffraction and Rietveld refinement confirm the stabilization of the cubic phase for all compounds in the entire temperature range considered. The substitutions of W at the Mo site produce a decrement in the lattice parameter. The thermal expansion coefficients in the high-temperature range of the W-substituted ceramics, as determined by dilatometry, are much higher than that of the unmodified sample. The impedance spectra have been modeled using a modified genetic algorithm within 300–600◦C. A distribution function of the relaxation times is obtained, and the contributions of ohmic drop, grains and grain boundaries to the conductivity have been identified. Overall, our investigation provides information about cationic substitution and insights into the understanding of oxide ion conductivity in LAMOX-based compounds for developing solid oxide fuel cells. © 2021 by the authors. Licensee MDPI, Basel, Switzerland.

### RE164
- ZoteroKey: WRDTEMHG
- 相关性等级: B
- 发表年份: 2018
- 作者: Paul, T.; Tsur, Y.
- 标题: Effect of isovalent doping on grain boundary conductivity for La2Mo2O9 oxide ion conductor: a distribution function of relaxation times approach
- 期刊: Solid State Ionics
- DOI: 10.1016/j.ssi.2018.05.011
- 摘要: In this work we have studied the effect of grain boundary space charge on oxide ion conductivity of La<inf>2−x</inf>Er<inf>x</inf>Mo<inf>2</inf>O<inf>9</inf> (0.05 ≤ x ≤ 0.25) ionic conductors. Microstructure is studied by scanning electron microscopy and high resolution transmission electron microscopy. Impedance spectra are analyzed in the frame work of impedance spectroscopy genetic programming method. A distribution function of relaxation times model is obtained, which is comprised of two peaks and correlated with the contribution from grain and grain boundary conductivities. The activation energies obtained for both grain and grain boundary conductivities confirm thermally activated hopping of oxygen. Theoretical analysis is carried out to estimate the grain boundary space charge potential at different temperatures for all compositions. The depletion of oxygen vacancies in the space charge layer is also determined. Despite the fact that Er is an isovalent dopant, both the space charge potential and oxygen vacancies are found to be composition dependent. The increase in space charge potential is related to decrease in grain boundary conductivity. © 2018 Elsevier B.V.

### RE165
- ZoteroKey: RCVNX8QA
- 相关性等级: B
- 发表年份: 2019
- 作者: Paul, T.; Yavo, N.; Lubomirsky, I.; Tsur, Y.
- 标题: Determination of grain boundary conductivity using distribution function of relaxation times (DFRT) analysis at room temperature in 10 mol% Gd doped ceria: a non-classical electrostrictor
- 期刊: Solid State Ionics
- DOI: 10.1016/j.ssi.2018.12.013
- 摘要: The electrical conductivity of Ce<inf>0.90</inf>Gd<inf>0.10</inf>O<inf>1.95</inf> oxide ion conductor is studied, emphasizing distribution function of relaxation times (DFRT) analysis of impedance spectroscopy measurements. The corresponding powder has been prepared by co-precipitation method and sintered at 1300 °C. The formation of the fluorite phase is confirmed by X-ray diffraction. The temperature dependence of ionic conductivity has been studied at different bias voltages. The impedance spectra are analysed by impedance spectroscopy genetic programming (ISGP) that finds an analytic form of the DFRT. Interestingly, both the grain and grain boundary conductivities can be identified at room temperature by analysing the DFRTs. At higher temperatures and higher bias voltages, the grain boundary diffusion process of oxygen ions is identified. Both the grain and grain boundary activation energies are bias independent. © 2018 Elsevier B.V.

### RE166
- ZoteroKey: UIYE3FXH
- 相关性等级: C
- 发表年份: 2024
- 作者: Pei, F.; Huang, Y.; Wu, L.; Zhou, S.; Kang, Q.; Lin, W.; Liao, Y.; Zhang, Y.; Huang, K.; Shen, Y.; Yuan, L.; Sun, S.-G.; Li, Z.; Huang, Y.
- 标题: Multisite crosslinked poly(ether-urethane)-based polymer electrolytes for high-voltage solid-state lithium metal batteries
- 期刊: Advanced Materials
- DOI: 10.1002/adma.202409269
- 摘要: Utilizing solid-state polymer electrolytes (SPEs) in high-voltage Li-metal batteries is a promising strategy for achieving high energy density and safety. However, the SPEs face the challenges such as undesirable mechanical strength, low ionic conductivity and incompatible high-voltage interface. Here, a novel crosslinked poly(ether-urethane)-based SPE with a molecular cross-linked structure is fabricated to create high-throughput Li+ transport pathway. The amino-modified Zr-porphyrin-based metal-organic frameworks (ZrMOF) are introduced as multisite cross-linking nodes and polymer chain extenders. The abundant ether/ketonic-oxygen and Lewis acid sites in the SPE achieve high Li+ conductivity (5.7 × 10−4 S cm−1 at 30 °C) and Li+ transference number (0.84). The interpenetrating cross-linked structure of SPE with robust mechanical strength results in a record cycle life of 8000 h in Li||Li symmetric cell. The high structural stability of ZrMOF and abundant electron-withdrawing urethane/ureido groups in the SPE with high oxidation potential (5.1 V) enables a discharge capacity of 182 mAh g−1 at 0.3 C over 500 cycles in a LiNi<inf>0.8</inf>Co<inf>0.1</inf>Mn<inf>0.1</inf>O<inf>2</inf>||Li cell. Remarkably, a high energy density of 446 Wh kg−1 in a 1.5-Ah pouch cell is obtained with high loading cathode (≈4 mAh cm−2), demonstrating a great prospect of the current SPE for practical application in solid-state, high-voltage Li-metal batteries. © 2024 Wiley-VCH GmbH.

### RE167
- ZoteroKey: 7BENYC6S
- 相关性等级: A
- 发表年份: 2024
- 作者: Peng, X.-L.; Xu, B.-X.
- 标题: Unraveling impacts of polycrystalline microstructures on ionic conductivity of ceramic electrolytes by computational homogenization and machine learning
- 期刊: Journal of Applied Physics
- DOI: 10.1063/5.0223138
- 摘要: The ionic conductivity at the grain boundaries (GBs) in oxide ceramics is typically several orders of magnitude lower than that within the grain interior. This detrimental GB effect is the main bottleneck for designing high-performance ceramic electrolytes intended for use in solid-state lithium-ion batteries, fuel cells, and electrolyzer cells. The macroscopic ionic conductivity in oxide ceramics is essentially governed by the underlying polycrystalline microstructures where GBs and grain morphology go hand in hand. This provides the possibility to enhance the ion conductivity by microstructure engineering. To this end, a thorough understanding of microstructure-property correlation is highly desirable. In this work, we investigate numerous polycrystalline microstructure samples with varying grain and grain boundary features. Their macroscopic ionic conductivities are numerically evaluated by the finite element homogenization method, whereby the GB resistance is explicitly regarded. The influence of different microstructural features on the effective ionic conductivity is systematically studied. The microstructure-property relationships are revealed. Additionally, a graph neural network-based machine learning model is constructed and trained. It can accurately predict the effective ionic conductivity for a given polycrystalline microstructure. This work provides crucial quantitative guidelines for optimizing the ionic conducting performance of oxide ceramics by tailoring microstructures. © 2024 Author(s).

### RE168
- ZoteroKey: SN4EY2PF
- 相关性等级: B
- 发表年份: 2025
- 作者: Philipp, M.C.J.; Kuhn, Y.; Latz, A.; Horstmann, B.
- 标题: Physics-based inverse modeling of battery degradation with bayesian methods
- 期刊: ChemSusChem
- DOI: 10.1002/cssc.202402336
- 摘要: To further improve lithium-ion batteries, a profound understanding of complex battery processes is crucial. Physical models offer understanding but are difficult to validate and parameterize. Therefore, automated machine-learning methods are necessary to evaluate models with experimental data. Bayesian methods, e.g., Expectation Propagation + Bayesian Optimization for Likelihood-Free Inference (EP-BOLFI), stand out as they capture uncertainties in models and data while granting meaningful parameterization. An important topic is prolonging battery lifetime, which is limited by degradation, such as the solid-electrolyte interphase (SEI) growth. As a case study, EP-BOLFI is applied to parametrize SEI growth models with synthetic and real degradation data. EP-BOLFI allows for incorporating human expertise in the form of suitable feature selection, which improves the parametrization. It is shown that even under impeded conditions, correct parameterization is achieved with reasonable uncertainty quantification, needing less computational effort than standard Markov Chain Monte Carlo methods. Additionally, the physically reliable summary statistics show if parameters are strongly correlated and not unambiguously identifiable. Further, Bayesian Alternately Subsampled Quadrature (BASQ) is investigated, which calculates model probabilities, to confirm electron diffusion as the best theoretical model to describe SEI growth during battery storage. © 2025 The Author(s). ChemSusChem published by Wiley-VCH GmbH.

### RE169
- ZoteroKey: S75QJT9I
- 相关性等级: C
- 发表年份: 2025
- 作者: Pshyk, O.V.; Zhuk, S.; Patidar, J.; Wieczorek, A.; Sharma, A.; Michler, J.; Cancellieri, C.; Stevanović, V.; Siol, S.
- 标题: Discovering stable amorphous ceramics: from computational prediction to thin-film synthesis
- 期刊: Advanced Materials
- DOI: 10.1002/adma.202501074
- 摘要: Amorphous materials offer unique functional characteristics, which are not observed in their crystalline counterparts making them invaluable for many applications in science and technology, such as electronic and optical devices, solid-state batteries, and protective coatings. However, finding compositions that are stable against crystallization and/or phase separation, and at the same time offer the needed functionality in the amorphous phase is still largely done by serendipity or trial-and-error. In this work, using yttrium tungsten nitride as a prototype, it is shown how computational random structure sampling provides a robust method to identify compositions that exhibit a highly corrugated potential energy surface with many narrow local minima, which are consequently hard to crystallize and remain stable in the amorphous phase. Synthesis experiments prove that the predicted nitride is readily synthesized in an amorphous phase with no detectable precipitates. High-throughput and conventional characterization of structural, physical, and functional properties of the discovered amorphous nitride compound reveal its attractive properties and possible application potential. The proposed workflow combining theory and experiment is broadly applicable to the discovery of a wide range of amorphous ceramic materials, paving the way for advanced amorphous materials for diverse emerging technologies. © 2025 Wiley-VCH GmbH.

### RE170
- ZoteroKey: EPWAGPC4
- 相关性等级: D
- 发表年份: 2025
- 作者: Qian, G.; Zhu, Z.; Sun, Y.; Zheng, Y.; Han, X.; Ouyang, M.
- 标题: Cross-capacity internal temperature estimation in lithium-ion batteries using multiple impedance features from the negative electrode
- 期刊: Applied Energy
- DOI: 10.1016/j.apenergy.2025.126259
- 摘要: The internal temperature (IT) of lithium-ion batteries (LIBs) is a critical parameter influencing their operational safety and reliability. Electrochemical impedance spectroscopy (EIS), as a non-destructive diagnostic method, shows a strong correlation with IT. However, conventional EIS measurements at a single frequency point are often affected by variations in the state of charge (SOC) and battery capacity, which limits their accuracy in IT estimation. To address this issue, a negative electrode (Neg) EIS acquisition method based on a reference electrode is proposed. The performance of raw and analyzed EIS features in IT estimation is systematically compared. A gradient boosting decision tree model is constructed, with EIS data from 1.7 Ah small-capacity battery used for training and data from 3.4 Ah large-capacity battery used for test, enabling generalized modeling across different capacities. The results demonstrate that IT estimation based on Neg EIS significantly outperforms that based on battery EIS. Notably, the prediction error of the solid electrolyte interphase (SEI) impedance features reduces by nearly 3 °C, and the minimum estimation error of the Neg impedance phase angle reaches 1.33 °C. This improvement is attributed to the selected feature frequencies falling within the SEI-responsive region of the Neg, which ensures high temperature sensitivity while effectively mitigating SOC interference. Furthermore, the optimized impedance phase angle feature is obtainable from a single frequency point (15.8 Hz), providing a feasible, efficient, and low-cost solution for real-time online IT monitoring in LIBs. © 2025 Elsevier Ltd

### RE171
- ZoteroKey: FC7H77WK
- 相关性等级: B
- 发表年份: 2021
- 作者: Ragone, M.; Yurkiv, V.; Ramasubramanian, A.; Kashir, B.; Mashayek, F.
- 标题: Data driven estimation of electric vehicle battery state-of-charge informed by automotive simulations and multi-physics modeling
- 期刊: Journal of Power Sources
- DOI: 10.1016/j.jpowsour.2020.229108
- 摘要: State-of-charge (SOC) estimation in a lithium-ion battery (LIB) is a crucial task of the battery management system (BMS) in battery electric vehicle (BEV) applications. In this work, we propose a modeling framework for SOC estimation using different machine learning (ML) methods, i.e. support vector regressor (SVR), artificial neural network (ANN), and long-short term memory (LSTM) network. The necessary training data have been developed using Matlab/Simulink automotive simulations of BEV, integrated with an electrochemical Comsol Multiphysics model of LIBs. The developed multi-physics model of BEV and LIBs operation allows to investigate the effect of driving conditions on the electrochemical and degradation (i.e., the solid electrolyte interphase – SEI – formation and decomposition) processes occurring inside batteries of different chemistries adopted in the Tesla S and Nissan Leaf BEVs. Our study remarks also the importance of taking into account the different components of BEV in the development of informative datasets, which are required for the implementation of learning algorithms for SOC evaluation. Thus, the proposed work establishes a basis for the generation of realistic training data based on simulations of BEV and LIBs dynamic response, which allows a more precise SOC estimation based on data-driven approaches. © 2020 Elsevier B.V.

### RE172
- ZoteroKey: KGTESK75
- 相关性等级: B
- 发表年份: 2025
- 作者: Raja, M.A.; Kim, W.; Kim, W.; Lim, S.H.; Kim, S.S.
- 标题: Computational micromechanics and machine learning-informed design of composite carbon fiber-based structural battery for multifunctional performance prediction
- 期刊: ACS Applied Materials & Interfaces
- DOI: 10.1021/acsami.4c19073
- 摘要: Integrating load-bearing and energy storage capabilities within a single material system, known as multifunctional structural batteries, holds immense promise for advancing structural energy storage technologies. These systems offer significant weight reduction and enhanced safety, but their commercialization is hindered by challenges due to vast unexplored design spaces and costly trial-and-error processes. In this work, we employ an experimentally validated computational framework to accelerate the design of carbon fiber (CF)-based structural batteries impregnated with solid polymer electrolyte (SPE). To analyze the mechanical behavior, a finite element analysis (FEA) model powered by computational micromechanics was used to investigate the CF/SPE interface and damage mechanisms to predict the macro-effective material properties. To preform accurate forecasts on energy storage, a data-driven machine learning approach based on artificial neural networks (ANN) was optimized via a Bayesian optimization algorithm to predict the structural battery’s future capacity. Furthermore, we validate the optimized ANN model in a rapid capacity degradation condition, showcasing the suitability of such algorithms for studying coupled multifunctional structures under mechanical and electrochemical loads, providing promising insights for optimizing the development of multifunctional composites. © 2025 The Authors. Published by American Chemical Society.

### RE173
- ZoteroKey: K47QUD9T
- 相关性等级: D
- 发表年份: 2025
- 作者: Reddy, S.; Gomes, C.
- 标题: Development of a simulation model to design lightning protection measures for an overhead railway traction system in South Africa
- 期刊: 
- DOI: 10.1109/APL65034.2025.11108795
- 摘要: An advanced external and internal Lightning Protection System (LPS) was developed and analyzed using MATLAB/Simulink for a 25 kV, 50 Hz electrified railway line between the coal mines of Richards Bay and the harbor, an area with extremely high lightning Ground Flash Density (GFD). The LPS aimed to prevent dielectric breakdown of insulating components and magnetic saturation of the traction transformer during direct and indirect lightning strikes. The study evaluated three lightning current injection points: the railway mast, overhead catenary conductor, and pantograph interface. The external LPS employed Extended Mast Terminals (EMTs), double-shielded down conductors, shield wires, and ground electrode networks to safely dissipate lightning-induced transients. Optimal EMT and shield wire elevations were determined using the Rolling Sphere Method (RSM) to maximize shielding effectiveness. Internally, the system used idealized Metal-Oxide Varistors (MOVs) at key points, the mast, conductor, and pantograph, to protect sensitive electrical components from overvoltages. Simulation results showed that without an LPS, lightning strikes could cause catastrophic dielectric failure and transformer saturation due to large transient overcurrents. With the LPS in place, MOVs successfully clamped these surges, mitigating harmful effects and ensuring system integrity. The framework proved scalable and adaptable for similar high-voltage railway systems in lightningprone regions, enhancing infrastructure resilience against severe electromagnetic disturbances. © 2025 IEEE.

### RE174
- ZoteroKey: QYQRMJNY
- 相关性等级: B
- 发表年份: 2023
- 作者: Ren, F.; Liang, Z.; Zhao, W.; Zuo, W.; Lin, M.; Wu, Y.; Yang, X.; Gong, Z.; Yang, Y.
- 标题: The nature and suppression strategies of interfacial reactions in all-solid-state batteries
- 期刊: Energy & Environmental Science
- DOI: 10.1039/d3ee00870c
- 摘要: Solid-state Li batteries are promising energy storage devices owing to their high safety and high theoretical energy density. However, the serious interfacial reaction between solid state electrolytes and cathodes deteriorates the battery performance, impeding the realization of long-term cyclability. The buried nature of the interphase layer presents a significant challenge in achieving a comprehensive understanding of the underlying interfacial reaction mechanisms. Herein, we systematically explore the interfacial reaction evolutions and interphase compositions and electronic properties between the popular oxide cathodes and sulfide solid electrolytes (SSEs). This includes analysis of the chemical and electrochemical reactions between cathodes/coatings and SSEs, as well as the electrochemical self-decomposition of SSEs by thermodynamic phase equilibrium analysis. We disclose that the driving force of the electrochemical reaction at the chemical potential of μ<inf>Li</inf> is much stronger than that of the chemical reaction, which dominates the interfacial reaction. Preventing the formation of an electronically conductive interphase is crucial in inhibiting the continuous interfacial degradation during long-term cycling, which can be achieved through the optimized combination of cathodes and SSEs, as well as the introduction of functional coatings between them. Based on these findings, the percentage of molar fraction (f) of electronically conductive species in the formed interphase is proposed as a key factor for indicating the interfacial stability for the first time. Furthermore, we propose a specific high-throughput screening scheme to filter the functional coating materials by comprehensively evaluating their functionality. The tiered screening identifies 48 coating materials with optimal properties. The work highlights the significant roles of rational coupling of the cathodes and SSEs, and optimizing interfacial coating materials for solid-state batteries. It opens new avenues for engineering an interphase with improved interfacial compatibility to realize long-term cyclability. © 2023 The Royal Society of Chemistry.

### RE175
- ZoteroKey: DYU5LUNG
- 相关性等级: B
- 发表年份: 2025
- 作者: Ren, F.; Wang, F.; Zhang, Y.; Wang, S.
- 标题: Interface degradation mechanisms between lithium metal and halide electrolytes and their suppression strategies
- 期刊: Kuei Suan Jen Hsueh Pao/Journal of the Chinese Ceramic Society
- DOI: 10.14062/j.issn.0454-5648.20250005
- 摘要: Introduction Conventional liquid electrolyte-based lithium-ion batteries have achieved a great commercial success. However, their energy density has theoretical limits, and safety concerns such as electrolyte leakage and thermal runaway remain. Replacing liquid electrolytes with inorganic, nonflammable solid electrolytes can significantly enhance battery safety and potentially enable the application of lithium metal anode in all-solid-state batteries (ASSBs), thereby further improving the energy density. Recent development on solid electrolyte materials has advanced rapidly, with significant improvements in ionic conductivity. Among them, halide electrolytes exhibit a high oxidative stability (i.e., ~4 V) and an excellent compatibility with high-voltage cathodes. However, cations (e.g., Zr4+, Al3+, In3+, Y3+) in the electrolyte reduce when halide electrolytes come into contact with lithium metal, forming metallic or alloy phases. These electronically conductive phases could cause continuous electrolyte decomposition, ultimately leading to battery failure. To improve interfacial stability, some strategies such as electrolyte doping, introducing interfacial buffer layers, and employing bilayer solid electrolyte structures are implemented to suppress interfacial reactions. However, the selection of buffer layer materials remains limited to a few commonly used compounds, and the degradation mechanisms at the lithium metal/halide electrolyte interface are still unclear in the atomic scale. This study was to employ theoretical calculations to systematically analyze the interfacial reaction between halide electrolytes and lithium metal, including the electronic conductivity of interfacial reaction products and the effects of volume changes. Methodes The reaction phase equilibria between two contacting solid materials could be constructed by the Pymatgen (Python Materials Genomics) module. Based on enthalpy data retrieved from the Materials Project (MP) database, the interfacial reaction energy was calculated to predict the thermodynamic stability of different materials. This approach is widely used to study the interfacial stability between electrolytes and electrodes in batteries. The fundamental principle is to conceptualize two contacting materials, A and B, as a pseudo-binary system: (Formula presented) where x is the mole fraction of component A. The total energy of the pseudo-binary interfacial system can be described as the sum of the energies of components A and B, each weighted by their respective mole fractions: (Formula presented) The interfacial reaction energy is described as the reaction energy of the pseudo-binary interfacial system minus the decomposition energies of components A and B: (Formula presented) where E<inf>eq, interface</inf> is the interfacial reaction energy of the pseudo-binary interfacial system; E<inf>D</inf>(c<inf>A</inf>) and E<inf>D</inf>(c<inf>B</inf>) are the decomposition energies of components A and B, respectively; E<inf>D</inf> can be obtained by searching the chemical space of all elements of the components and constructing the phase diagram. N is the total number of atoms involved in the reaction. The molar percentage of the electronically conductive phase in the interfacial products is calculated and used as a descriptor for the electronic conductivity of the interphase layer after constructing the reaction phase equilibrium between A and B. The higher the molar percentage is, the stronger the electronic conductivity of the interface layer will be. For interface reaction phase equilibrium: x<inf>A</inf> A+x<inf>B</inf>B → x<inf>C</inf>C+x<inf>D</inf>D+x<inf>E</inf>E +··· . The volume change rate V<inf>c</inf> induced by the interfacial reaction can be calculated by (Formula presented) where x is the stoichiometric number of different components in the phase equilibrium; v is the volume of the reactant and product per unit molecule. Results and discussion The properties of interphases formed between Li-metal and solid electrolyte play a crucial role in the performance of all-solid-state batteries (ASSBs). If the interphase layer exhibits a mixed electronic and ionic conductivity (MIEC), continuous electrolyte decomposition will occur during battery cycling, thus leading to an increased interfacial resistance and an accelerated performance degradation. The complex interfacial reactions generate various interphases, whose volumes may change relative to the reactants (lithium metal and electrolyte). If the interphase layer undergoes volume shrinkage, interfacial separation may occur, exacerbating the inhomogeneous distribution of the interfacial electric field and current. It promotes lithium dendrite nucleation and growth at the interface. The calculation results indicate that the CPP of the interphase layer between halide electrolytes and Li-metal exceeds 9%, leading to the formation of MIEC, which can accelerate electrolyte decomposition during cycling. In addition, the volume shrinkage of interfacial interphase layer (V<inf>c</inf> < –17.4%) can also further intensify interfacial separation and dendrite growth. Therefore, optimizing electrolyte composition to reduce interfacial reactivity as well as minimizing CPP and V<inf>c</inf> are critical for improving ASSB performance. Based on these interfacial reaction characteristics, selecting coating materials that effectively suppress interfacial reactivity, form a passivating interphase, and exhibit minimal volume changes can significantly enhance the interfacial stability between the Li-metal anode and the electrolyte. Conclusions Halide electrolytes exhibited an intrinsic thermodynamic instability with Li-metal, originating from the reduction of metal cations in the electrolyte into metallic and alloy phases, with a CPP ranging from 9% to 20%. The presence of these electronically conductive phases rendered the interphases layer a MEIC, leading to continuous reduction of the electrolyte during battery cycling. Also, the interfacial reaction between Li-metal and Li-MF (M = Zr, Nb, Al, Ga, In, Ge, Sn) resulted in interphase layer that underwent volume contraction, with a volume change rate ranging from –36.2% to –17.4%. This could lead to interface separation and the formation of local voids at the interface, which was experimentally confirmed. These phenomena significantly impacted Li-metal deposition and dendrite growth, further deteriorating the performance of Li-metal ASSBs. Based on the interfacial reaction characteristics between Li-metal and halide electrolytes (V<inf>c</inf> < –17.4%, CPP > 9%), high-throughput screening was performed to identify materials that could effectively passivate the interface and mitigate reaction-induced volume changes, thereby enhancing the performance of ASSBs. The screening identified binary materials like Li<inf>3N</inf> and Li<inf>3P,</inf> along with the ternary material Li<inf>9NS3.</inf> These materials were validated to enhance the stability of the Li-metal/electrolyte interface, confirming the scientific validity and effectiveness of the screening criteria. © 2025 Chinese Ceramic Society. All rights reserved.

### RE176
- ZoteroKey: 4PHDRVRS
- 相关性等级: A
- 发表年份: 2024
- 作者: Ren, F.; Wu, Y.; Zuo, W.; Zhao, W.; Pan, S.; Lin, H.; Yu, H.; Lin, J.; Lin, M.; Yao, X.; Brezesinski, T.; Gong, Z.; Yang, Y.
- 标题: Visualizing the SEI formation between lithium metal and solid-state electrolyte
- 期刊: Energy & Environmental Science
- DOI: 10.1039/d3ee03536k
- 摘要: The solid electrolyte interphase (SEI) is regarded as the most important factor affecting the durability of lithium-metal anode in all-solid-state batteries (ASSBs). Despite its significance, the nucleation and growth mechanism of SEI is not yet well understood. Here, we elucidate the thermodynamics and kinetics governing SEI formation at the Li|β-Li<inf>3</inf>PS<inf>4</inf> interface at the atomic scale via thermodynamic phase equilibrium analysis and machine-learning-potential-assisted molecular dynamics (MD) simulations. An accurate moment tensor potential using the machine-learning method is developed for a reactive model of Li|β-Li<inf>3</inf>PS<inf>4</inf>. This potential enabled us to perform large-scale MD simulations with the model size expanded to the experimental dimensions (∼40 nm) while maintaining the same level of accuracy as density functional theory calculations. The results reveal a four-stage evolution process at the Li|β-Li<inf>3</inf>PS<inf>4</inf> interface, namely (i) fast ion diffusion, (ii) nucleation, (iii) Li<inf>2</inf>S growth, and (iv) stabilization. Notably, we demonstrate that the SEI can be categorized into crystalline and amorphous regions. The simulated SEI thickness, structure, and composition closely match experimental findings, validating the accuracy of the MD simulations. We further disclose the significant impact of ion diffusion kinetic limitations on the phase formation and crystallization of interfacial products. Furthermore, we shed light on the detailed potential energy (PE) distribution of lithium along the direction perpendicular to the interface. This information is crucial for better understanding interfacial ion mobility. © 2024 The Royal Society of Chemistry.

### RE177
- ZoteroKey: 7TRFJZ6H
- 相关性等级: A
- 发表年份: 2022
- 作者: Ren, Y.; Zhang, K.; Zhou, Y.; Cao, Y.
- 标题: Phase-field simulation and machine learning study of the effects of elastic and plastic properties of electrodes and solid polymer electrolytes on the suppression of Li dendrite growth
- 期刊: ACS Applied Materials & Interfaces
- DOI: 10.1021/acsami.2c03000
- 摘要: Lithium (Li) dendrite growth in Li batteries is a long-standing problem, which causes critical safety concerns and severely limits the advancement of rechargeable Li batteries. Replacing a conventional liquid electrolyte with a solid electrolyte of high mechanical strength and rigidity has become a potential approach to inhibiting the Li dendrite growth. However, there still lacks an accurate understanding of the role of the mechanical properties of the metal electrode and the solid electrolyte in the Li dendrite growth. In this work, we develop a phase-field model coupled with the elastoplastic deformation to investigate the Li dendrite growth and its inhibition in the cell. Different mechanical properties, including the elastic modulus and the initial yield strength of both the metal electrode and the solid electrolyte, are explored to understand their independent roles in the inhibition of Li dendrite growth. High-throughput phase-field simulations are performed to establish a database of relationships between the aforementioned mechanical properties and the Li dendrite morphology, based on which a compressed-sensing machine learning model is trained to derive interpretable analytical correlations between the key material parameters and the dendrite morphology, as described by the dendrite length and area ratio. It is revealed that the Li dendrite can be effectively inhibited by electrolytes of high elastic moduli and initial yield strengths. Meanwhile, the role of the yield strength of the Li metal is also critical when the yield strength of the electrolyte becomes low. This work provides a fundamental understanding of the dendrite inhibition by mechanical suppression and demonstrates a computational data-driven methodology to potentially guide the electrode and electrolyte material selection for better inhibition of the dendrite growth. © 2022 American Chemical Society. All rights reserved.

### RE178
- ZoteroKey: 3D3H3V7B
- 相关性等级: D
- 发表年份: 2015
- 作者: Rodriguez-Rodriguez, J.R.; Torres-Jiménez, J.; Contreras-Aguilar, L.A.; Cabrera, N.
- 标题: Reactive current elimination in DC/DC DAB converters based on novel equivalents values modulation (EVM)
- 期刊: IEICE Electronics Express
- DOI: 10.1587/elex.12.20150197
- 摘要: Actually the Dual Active Bridge converter (DAB) is emerging as a key technology for applications in systems with DC-DC conversion stages, such as; electric vehicles, solid state transformers, batteries charge and DC grids interconnection. In this paper a novel modulation method for Dual Active Bridge (DAB) Converters, called Equivalents Values Modulation (EVM) is proposed. The main characteristic of EVM is the bidirectional transfer flow of active current without generating reactive currents or return currents, in both DC ports and in all operation range of the converter. This characteristic allows overcoming the actual limitations of the most significant modulation techniques for DAB converters as SPCS, DSPCS and Independent Surfaces, thus deriving the following advantages: 1) reduce the stress of current semiconductor devices, 2) minimizes peak to peak currents at the ports of DC converter and 3) reduces the RMS current in the transformer. The Laboratory experimental results, mathematical models and simulations show that the modulation method EVM, is the most suitable for controlling the power flow between the two ports of DC. © IEICE 2015.

### RE179
- ZoteroKey: KUPSPN3B
- 相关性等级: D
- 发表年份: 2022
- 作者: Rosbakh, S.; Pichler, M.; Poschlod, P.
- 标题: Machine-learning algorithms predict soil seed bank persistence from easily available traits
- 期刊: Applied Vegetation Science
- DOI: 10.1111/avsc.12660
- 摘要: Question: Soil seed banks (SSB), i.e. pools of viable seeds in the soil and on its surface, play a crucial role in plant biology and ecology. Information on seed persistence in soil is of great importance for fundamental and applied research, yet compiling data sets on this trait still requires enormous efforts. We asked whether the machine-learning (ML) approach could be used to infer and predict SSB properties of a regional flora based on easily available data. Location: Eighteen calcareous grasslands located along an elevational gradient of almost 2000 m in the Bavarian Alps, Germany. Methods: We compared a commonly used ML model (random forest) with a conventional model (linear regression model) as to their ability to predict SSB presence/absence and density using empirical data on SSB characteristics (environmental, seed traits and phylogenetic predictors). Further, we identified the most important determinants of seed persistence in soil for predicting qualitative and quantitative SSB characteristics using the ML approach. Results: We demonstrated that the ML model predicts SSB characteristics significantly better than the linear regression model. A single set of predictors (either environment, or seed traits, or phylogenetic eigenvectors) was sufficient for the ML model to achieve high performance in predicting SSB characteristics. Importantly, we established that a few widely available SSB predictors can achieve high predictive power in the ML approach, suggesting a high flexibility of the developed approach for use in various study systems. Conclusions: Our study provides a novel methodological approach that combines empirical knowledge on the determinants of SSB characteristics with a modern, flexible statistical approach based on ML. It clearly demonstrates that ML can be developed into a key tool to facilitate labor-intensive, costly and time-consuming functional trait research. © 2022 The Authors. Applied Vegetation Science published by John Wiley & Sons Ltd on behalf of International Association for Vegetation Science.

### RE180
- ZoteroKey: CJ89WKUQ
- 相关性等级: C
- 发表年份: 2025
- 作者: Ryu, M.; Park, S.-O.; Lim, S.; Lee, H.; Lee, J.H.; Lee, G.; Bae, K.Y.; Kim, J.Y.; Kong, Y.; Son, S.; Kang, K.; Park, J.H.
- 标题: Low-strain metal–organic framework negative electrode for stable all-solid-state batteries
- 期刊: Nature Communications
- DOI: 10.1038/s41467-025-64711-5
- 摘要: All-solid-state batteries face critical mechanical challenges, particularly when employing Li-metal, Si-based, or initially anode-free configurations, due to substantial volume changes of the negative electrode within rigid cell architectures during cycling. Such fluctuations generate considerable mechanical stress, which can lead to both bulk and interfacial degradation, posing serious risks to long-term stability. This problem is further amplified in stacked cell configurations, where mechanical integrity is critical. To address this, we investigate metal–organic frameworks as low-strain negative electrodes integrated with the argyrodite Li<inf>6</inf>PS<inf>5</inf>Cl<inf>0.5</inf>Br<inf>0.5</inf> solid electrolyte in sulfide-based all-solid-state batteries. Notably, the Co-based metal–organic framework containing a thiophenedicarboxylic acid linker exhibits high structural reversibility, retaining 82% of its capacity with only 1.04% volume change after 700 cycles at 30 °C (1.5 mA cm−2). Operando pressure and displacement analysis further confirm negligible mechanical strain during cell operation. Moreover, a pouch-type full cell maintains stable performance for 50 cycles at 30 °C under a low stack pressure of 5 MPa (0.5 mA cm−2), demonstrating the promise of metal–organic frameworks as low-strain electrodes for durable all-solid-state battery architectures. © The Author(s) 2025.

### RE181
- ZoteroKey: W5KM6L2X
- 相关性等级: B
- 发表年份: 2025
- 作者: Ryzhov, A.; Rajinovic, K.; Kuehnelt, H.; de Gennaro, M.
- 标题: Explainable real-time data driven method for battery electric model reconstruction via tensor train decomposition
- 期刊: Journal of Power Sources
- DOI: 10.1016/j.jpowsour.2024.235627
- 摘要: The global energy transition is based on renewable energy sources and batteries to store electrical energy. Efficient use of batteries requires accurate state estimation algorithms and proper control. In this paper, a data-driven method for estimating a battery dynamic model using a Tensor Train (TT) is designed and tested. The method intrinsic efficiency in handling high-dimensional data allows one to develop an algorithm, that can use a batch of observable variables to reconstruct a system dynamics with negligible computational costs and reliable accuracy, as well as without any preliminary characterization test data. Here, the method is applied to reconstruct a dynamic battery model from operational data and tested upon a solid state lithium-ion battery cell. Furthermore, the explanatory power of the method is demonstrated by extracting the open circuit voltage and the impedance in the form of a relaxation times distribution, as well as the activation energy related to temperature dependence, and its accuracy is further validated against the results of standard battery characterization tests. Due to intrinsic scalability and low computational costs, the method can become a part of AI-driven battery management systems, thus improving battery durability and safety, as well as helping to optimize time-consuming battery characterization tests. © 2024 Elsevier B.V.

### RE182
- ZoteroKey: 9L8XJLUN
- 相关性等级: C
- 发表年份: 2021
- 作者: Sacci, R.L.; Bennett, T.H.; Drews, A.R.; Anandan, V.; Kirkham, M.J.; Daemen, L.L.; Nanda, J.
- 标题: Phase evolution during lithium-indium halide superionic conductor dehydration
- 期刊: Journal of Materials Chemistry A
- DOI: 10.1039/d0ta10012a
- 摘要: Select rare-earth alkali halides have demonstrated high lithium ion conductivity. The conductivity appears to be related to the stability of the crystal phase, ordering of the lithium sublattice and the amount of residual H2O. Li3InCl6 can be synthesized from concentrated aqueous solution through controlled dehydration. Here, we track Li3InCl6 dehydration using a multimodal approach that combines thermogravimetric, spectroscopic, X-ray diffraction, and neutron scattering techniques. In situ X-ray diffraction suggests a single phase transition caused by dehydration, in disagreement with spectroscopic and thermodynamic measurements. Neutron scattering, being sensitive toward the H2O and Li sublattices, reveals multiple phase transitions. We show that the loss of the final trace H2O leads to strain and grain boundary formation. Thus, controlled dehydration may be a viable strategy for high-throughput processing for roll-to-roll manufacturing of REAH solid electrolytes. © 2021 The Royal Society of Chemistry.

### RE183
- ZoteroKey: L5R54SCU
- 相关性等级: B
- 发表年份: 2023
- 作者: Sang, J.; Tang, B.; Pan, K.; He, Y.-B.; Zhou, Z.
- 标题: Current status and enhancement strategies for all-solid-state lithium batteries
- 期刊: Accounts of Materials Research
- DOI: 10.1021/accountsmr.2c00229
- 摘要: All-solid-state lithium batteries have received considerable attention in recent years with the ever-growing demand for efficient and safe energy storage technologies. However, key issues remain unsolved and hinder full-scale commercialization of all-solid-state lithium batteries. Previously, most discussion only focused on how to achieve high energy density from the theoretical perspective. Herein, we analyze the real cases of different kinds of all-solid-state lithium batteries with high energy density to understand the current status, including all-solid-state lithium-ion batteries, all-solid-state lithium metal batteries, and all-solid-state lithium-sulfur batteries. First, we propose a general calculation method to visually compare the above battery systems partly due to no normative parameters for solid-state batteries. After then, we discuss and interpret the key parameters and current situation of all-solid-state lithium batteries. Through the summary and analysis of the frontier, one can find that, although some breakthrough has been made in energy density and areal capacity for solid-state batteries, there are still many aspects to be improved such as power density and rate performance. Therefore, in response to the challenges, we propose possible directions for future development, including the ways to prepare different kinds of solid electrolyte films to reduce the proportion of inactive substances in the cell. The advantages and disadvantages are discussed about three typical solid-state electrolyte films (inorganic solid electrolyte, solid polymer electrolyte, and composite solid electrolyte). In addition, potential candidate anodes with high capacity and cathodes with high voltage and/or high capacity are also discussed in details. The combination of lithium metal anodes with ultrahigh capacity and cathodes with both high capacity and high voltage is the current mainstream direction. However, the interface problems have become the most pressing factor on the application. Therefore, we introduce the origin of interfaces and interphases and discuss how to build a stable electrode/solid electrolyte interface. One thing is clear that artificial solid electrolyte interphases and composite solid electrolytes are effective to obtain stable anode/solid electrolyte interfaces, which can prevent lithium from constantly reacting with solid electrolytes, ensure the uniform lithium deposition and prevent the formation of lithium dendrites. For the cathode/solid electrolyte interface, reasonable composite cathodes, multilayer design, and composite solid electrolytes can optimize the electrode and interface for stable cycles at high voltages and high current densities. Furthermore, the contribution of high-throughput computations and machine learning is introduced in accelerating materials screening and development. Among them, progress has been made in solid electrolytes and artificial solid electrolyte interphases through materials genome engineering and machine learning. Finally, we provide some outlook for the future development. We hope that this Account could help understand the current status and inspire more future breakthrough for all-solid-state lithium batteries. © 2023 Accounts of Materials Research. Co-published by ShanghaiTech University and American Chemical Society. All rights reserved.

### RE184
- ZoteroKey: 7SEHYIWY
- 相关性等级: B
- 发表年份: 2020
- 作者: Sang, J.; Yu, Y.; Wang, Z.; Shao, G.
- 标题: Theoretical formulation of Li3: a + bNaXb(X = halogen) as a potential artificial solid electrolyte interphase (ASEI) to protect the Li anode
- 期刊: Physical Chemistry Chemical Physics
- DOI: 10.1039/d0cp00151a
- 摘要: A major problem against the realization of high energy density and safe solid Li-ion batteries lies in detrimental reactions at the interface between the lithium anode and the solid electrolytes. This makes it necessary to develop an artificial solid electrolyte interphase (ASEI) as an effective protective coating to the lithium anode, which is the "Holy Grail"to enable high energy density batteries owing to its extremely high capacity. Here in this work, we carried out high-throughput first-principles modelling in the framework of materials genome engineering to identify potential ASEIs based on lithium nitric halides Li3a+bNaXb (X: halogen F, Cl, Br, I). On the basis of comprehensive assessments covering material stability, ionic conductivity, elastic modulus, and electrochemical compatibility with Li and potential SSEs, we have identified lithium nitric halides such as Li6NCl3 as superb ASEI candidates in line with their adequate ionic conductivity and fairly wide electrochemical window from 0 to 2 V (vs. Li/Li+). This makes them compatible with the lithium anode and various well-recognized thiophosphate SSEs such as LGPS, Li6PS5Cl, and Li3PS4, which have typical reduction potentials around 1.71 V. Besides, the large elastic modulus (e.g. 61.12 GPa for Li6NCl3) could be highly effective against the formation of lithium dendrites. © the Owner Societies.

### RE185
- ZoteroKey: 4YGP3R69
- 相关性等级: C
- 发表年份: 2023
- 作者: Sato, K.; Yabuta, Y.; Kumada, K.; Fukui, K.-I.; Numao, M.; Kawada, T.
- 标题: Visualizing internal micro-damage distribution in solid oxide fuel cells
- 期刊: Journal of Power Sources
- DOI: 10.1016/j.jpowsour.2023.233059
- 摘要: Non-destructive evaluation of the bonding state between the components of all-solid-state power devices is important to ensure their performance and reliability. However, the thickness of all-solid-state power device components ranges from 10 to 100 μm, and their area ranges from 10 to 100 cm2. Furthermore, there are only a few methods for quantitatively observing large-area multi-layered interfaces, such as those in all-solid-state power devices, with a high spatial resolution. In this study, we investigated the use of terahertz waves, which are extremely permeable to oxides, in solid oxide fuel cells (SOFC), which are all-solid-state power devices, to evaluate the delamination of the interface between components. Specifically, the integrity of the cathode/intermediate layer interface of an anode-supported SOFC consisting of an anode/electrolyte/intermediate layer/cathode was evaluated. The obtained signals were classified using a self-organizing map, an information technology method, and then compared with the direct observation of the specimen cross-section. The classified terahertz wave signals and observation results were found to be in good agreement. Notably, this is the first time that terahertz waves have been used to quantitatively evaluate the interface delamination of all-solid-state power devices. © 2023

### RE186
- ZoteroKey: BC5EX7YL
- 相关性等级: A
- 发表年份: 2022
- 作者: Satpati, A.; Kandregula, G.R.; Ramanujam, K.
- 标题: Machine learning enabled high-throughput screening of inorganic solid electrolytes for regulating dendritic growth in lithium metal anodes
- 期刊: New Journal of Chemistry
- DOI: 10.1039/d2nj01827f
- 摘要: The Li-S secondary battery system has gained popularity owing to its advantage of a higher specific energy compared to Li-ion batteries. However, it suffers majorly due to Li dendrite formation, and the composition of the electrolyte plays an essential role in the formation of dendrites. The mechanical properties of the solid electrolyte and associated interphases can affect the microstructural evolution of the battery electrode and, consequently, its performance. The application of improved electrolytes having a reduced tendency of dendrite growth could enhance the application of Li-S battery systems as next-generation energy storage devices. Herein we applied machine learning (ML) tools for the generation of parameters and predict the structure-property correlation of electrolyte molecules. We have employed the decision tree regressor, random forest regressor, bagging regressor, and gradient boosting regression. It is, however, observed that gradient boosting regression performed the best in deciding the molecular properties in relation to the electrolyte performance. A total of 9353 materials with known properties were used to train the model before it was applied to 49 154 unknown molecules to predict their desirable properties using 134 descriptors. Finally, the best performing model was applied to the unknown molecules, and 30 compounds were shortlisted with suitable shear and bulk moduli, which are expected to have a lower dendrite forming tendency. The predicted materials are mostly metal borates of d block and f block elements. Considering the cost issue of lanthanides, some of the transition metal borates are finally assumed to be more suitable candidates as electrolytes in Li-S battery systems. The model is essentially successful in generating the structure-property correlation from a number of descriptors and a large pool of data. © 2022 The Royal Society of Chemistry.

### RE187
- ZoteroKey: W8YD3MMZ
- 相关性等级: A
- 发表年份: 2020
- 作者: Sendek, A.D.; Antoniuk, E.R.; Çubuk, E.D.; Ransom, B.; Francisco, B.E.; Buettner-Garrett, J.; Cui, Y.; Reed, E.J.
- 标题: Combining superionic conduction and favorable decomposition products in the crystalline lithium-boron-sulfur system: a new mechanism for stabilizing solid Li-ion electrolytes
- 期刊: ACS Applied Materials & Interfaces
- DOI: 10.1021/acsami.9b19091
- 摘要: We report a solid-state Li-ion electrolyte predicted to exhibit simultaneously fast ionic conductivity, wide electrochemical stability, low cost, and low mass density. We report exceptional density functional theory (DFT)-based room-temperature single-crystal ionic conductivity values for two phases within the crystalline lithium-boron-sulfur (Li-B-S) system: 62 (+9, -2) mS cm-1 in Li5B7S13 and 80 (-56, -41) mS cm-1 in Li9B19S33. We report significant ionic conductivity values for two additional phases: between 0.0056 and 0.16 mS/cm -1 in Li2B2S5 and between 0.0031 and 9.7 mS cm-1 in Li3BS3 depending on the room-temperature extrapolation scheme used. To our knowledge, our prediction gives Li9B19S33 and Li5B7S13 the second and third highest reported DFT-computed single-crystal ionic conductivities of any crystalline material. We compute the thermodynamic electrochemical stability window widths of these materials to be 0.50 V for Li5B7S13, 0.16 V for Li2B2S5, 0.45 V for Li3BS3, and 0.60 V for Li9B19S33. Individually, these materials exhibit similar or better ionic conductivity and electrochemical stability than the best-known sulfide-based solid-state Li-ion electrolyte materials, including Li10GeP2S12 (LGPS). However, we predict that electrolyte materials synthesized from a range of compositions in the Li-B-S system may exhibit even wider thermodynamic electrochemical stability windows of 0.63 V and possibly as high as 3 V or greater. The Li-B-S system also has a low elemental cost of approximately 0.05 USD/m2 per 10 μm thickness, which is significantly lower than that of germanium-containing LGPS, and a comparable mass density below 2 g/cm3. These fast-conducting phases were initially brought to our attention by a machine learning-based approach to screen over 12,000 solid electrolyte candidates, and the evidence provided here represents an inspiring success for this model. © © 2020 American Chemical Society.

### RE188
- ZoteroKey: 7AVFUNNY
- 相关性等级: A
- 发表年份: 2025
- 作者: Sha, W.; Han, Q.; Cheng, D.; Li, K.; Tian, L.; Tang, S.; Cao, Y.-C.
- 标题: Deep-learning-driven discovery of plasticizers for dry-processed solid-state electrolytes: high-throughput screening and experimental verification
- 期刊: Journal of Energy Storage
- DOI: 10.1016/j.est.2025.116293
- 摘要: Solid-state lithium batteries are poised for near-term commercialization, yet the development of advanced electrolytes remains crucial to enhancing energy density and expanding their operational temperature range. To identify promising plasticizers for composite polymer electrolytes and mitigate interfacial challenges, we employed high-throughput virtual screening (HTVS) driven by molecular representation learning. A novel cross-attention-based graph neural network model, CATNet, was developed for molecular property prediction. CATNet underwent pre-training on a dataset of 3.4 million molecules, followed by fine-tuning using a smaller dataset of a few hundred labeled molecular properties. Using a graph-based generative algorithm, fragment dissociation and random recombination of hundreds of traditional battery additives produced a candidate pool of over 1200 molecules. CATNet successfully identified 4-fluorobenzonitrile (FBN) as a promising plasticizer, with subsequent electrochemical characterization confirming its excellent ionic conductivity and electrochemical stability. Solid-state lithium batteries (LiFePO4/Li) employing FBN plasticizers and dry-processed electrolytes demonstrated an initial specific discharge capacity of 142 mAh/g and achieved a capacity retention of 87 % after 100 cycles. This study highlights the efficacy of combining pre-training and fine-tuning strategies to overcome the scarcity of labeled data in material science, paving the way for data-driven material optimization in solid-state lithium batteries and beyond. © 2025 Elsevier Ltd

### RE189
- ZoteroKey: PSXRZTD8
- 相关性等级: D
- 发表年份: 2024
- 作者: Shang, Y.; Kundi, V.; Pal, I.; Kim, H.N.; Zhong, H.; Kumar, P.; Kundu, D.
- 标题: Highly potent and low-volume concentration additives for durable aqueous zinc batteries: machine learning-enabled performance rationalization
- 期刊: Advanced Materials
- DOI: 10.1002/adma.202309212
- 摘要: The essential virtues of aqueous zinc battery chemistry stem from the energy-dense zinc metal anode and mild aqueous electrolytes. Yet, their incompatibility – as exposed by zinc's corrosion and associated dendrite problem – poses a challenge to achieving improved cycle life under practically relevant parameters. While electrolyte additives are a scalable strategy, additives that can function at low volume concentrations remain elusive. Here, through screening alkanol and alkanediol chemistries, 1,2-butanediol and pentanediol are unveiled as highly potent additives, which operate at a practical 1 volume% concentration owing to their ability to furnish dynamic solid–electrolyte interphase through pronounced interfacial filming. This unique mechanistic action renders effective corrosion and dendrite mitigation, resulting in up to five to twenty-fold zinc cyclability enhancement with a high Coulombic efficiency (up to 99.9%) and improved full-cell performance under demanding conditions, including at elevated temperatures. A machine learning-based analysis is presented to rationalize the additive performance relative to critical physicochemical descriptors, which can pave the way for a rational approach to efficient additive discoveries. © 2023 The Authors. Advanced Materials published by Wiley-VCH GmbH.

### RE190
- ZoteroKey: GP4UALIU
- 相关性等级: D
- 发表年份: 2025
- 作者: Sharma, A.; Chilipi, R.; V Praveen Kumar, K.V.P.
- 标题: Development of model predictive control for three-stage MMC-based solid state transformer to interconnect high and low voltage AC grids
- 期刊: IEEE Transactions on Industry Applications
- DOI: 10.1109/TIA.2025.3618598
- 摘要: The growing need for flexible and efficient power conversion has driven interest in solid-state transformers (SSTs) as a potential alternative to conventional transformers. This paper investigates a three-stage modular multilevel converter (MMC)-based SST designed for interfacing AC grids operating at different voltage levels while seamlessly integrating solar photovoltaic (SPV), battery energy storage (BES), and electric vehicle (EV) charging units. This paper further contributes a finite control-set model predictive control (FCS-MPC) scheme for the three-stage SST. Mathematical modeling of the SST is carried out, and prediction models for current and voltage are developed for each stage. Multi-variable cost functions are employed to directly generate switching pulses for the converters of the SST by incorporating system constraints directly into the optimization process. This approach eliminates the need for meticulous tuning, pulse width modulators, and reduces switching frequency. Furthermore, this paper also examines the AC fault ride-through operation of the SST during AC faults at high-voltage and low-voltage grids. In addition, a power management strategy is also investigated in this study to ensure optimal power distribution, efficient SPV and BES utilization, and dynamic local load management. A series of experiments is conducted on the hardware-in-loop platform to validate the advanced functionalities of the proposed FCS-MPC. The effectiveness of the proposed FCS-MPC against conventional control technique under both steady-state and dynamic conditions is presented. © 1972-2012 IEEE.

### RE191
- ZoteroKey: 82ZHFXFW
- 相关性等级: A
- 发表年份: 2025
- 作者: Shen, J.; Chen, J.; Xu, X.; Li, J.; Wang, Z.; Wang, Y.; Lin, P.; Sun, J.; Huang, B.; Zhao, T.
- 标题: Engineering d-p orbital hybridization in a single-atom-based solid-state electrolyte for lithium-metal batteries
- 期刊: Angewandte Chemie International Edition
- DOI: 10.1002/anie.202419367
- 摘要: Regulating lithium salt dissociation kinetics by enhancing the interaction between inorganic fillers and lithium salts is vital for enhancing the ionic conductivity in solid-state composite polymer electrolytes (CPEs). However, the influence of fillers’ external electronic environments on lithium salt dissociation dynamics remains unclear. Here, we design single-atom sites in metal–organic framework fillers for poly(ethylene oxide) (PEO)-based CPEs, boosting lithium salt dissociation through an electrocatalytic strategy. This strategy enhances lithium-ion conductivity by tuning the coupling strength between the d and p orbitals of the fillers, as captured by a newly identified descriptor (λ) via high-throughput density functional theory (DFT) calculations and machine learning. The optimal single atom (Ti) sites are incorporated into a ZIF-8 matrix for PEO-based CPEs, achieving an ionic conductivity exceeding 10−3 S cm−1 at 30 °C. Additionally, the electrolyte forms a robust solid electrolyte interphase and is compatible with LiCoO<inf>2</inf>, LiNi<inf>0.9</inf>Co<inf>0.05</inf>Mn0.05O<inf>2</inf>, and sulfur cathodes. Consequently, the solid-state lithium metal battery with the electrolyte demonstrates excellent cycling stability, maintaining performance over 5000 cycles at 10 C with LiFePO4 cathodes and stable operation at −30 °C. These findings highlight the transformative potential of engineering d-p orbital hybridization by incorporating single-atom sites into inorganic fillers for designing highly ion-conductive CPEs. © 2024 Wiley-VCH GmbH.

### RE192
- ZoteroKey: ISP6CTS4
- 相关性等级: C
- 发表年份: 2023
- 作者: Shi, P.; Ma, J.; Liu, M.; Guo, S.; Huang, Y.; Wang, S.; Zhang, L.; Chen, L.; Yang, K.; Liu, X.; Li, Y.; An, X.; Zhang, D.; Cheng, X.; Li, Q.; Lv, W.; Zhong, G.; He, Y.-B.; Kang, F.
- 标题: A dielectric electrolyte composite with high lithium-ion conductivity for high-voltage solid-state lithium metal batteries
- 期刊: Nature Nanotechnology
- DOI: 10.1038/s41565-023-01341-2
- 摘要: The ionic conductivity of composite solid-state electrolytes does not meet the application requirements of solid-state lithium (Li) metal batteries owing to the harsh space charge layer of different phases and low concentration of movable Li+. Herein, we propose a robust strategy for creating high-throughput Li+ transport pathways by coupling the ceramic dielectric and electrolyte to overcome the low ionic conductivity challenge of composite solid-state electrolytes. A highly conductive and dielectric composite solid-state electrolyte is constructed by compositing the poly(vinylidene difluoride) matrix and the BaTiO<inf>3</inf>–Li<inf>0.33</inf>La<inf>0.56</inf>TiO<inf>3–x</inf> nanowires with a side-by-side heterojunction structure (PVBL). The polarized dielectric BaTiO<inf>3</inf> greatly promotes the dissociation of Li salt to produce more movable Li+, which locally and spontaneously transfers across the interface to coupled Li<inf>0.33</inf>La<inf>0.56</inf>TiO<inf>3–x</inf> for highly efficient transport. The BaTiO<inf>3</inf>–Li<inf>0.33</inf>La<inf>0.56</inf>TiO<inf>3–x</inf> effectively restrains the formation of the space charge layer with poly(vinylidene difluoride). These coupling effects contribute to a quite high ionic conductivity (8.2 × 10−4 S cm−1) and lithium transference number (0.57) of the PVBL at 25 °C. The PVBL also homogenizes the interfacial electric field with electrodes. The LiNi<inf>0.8</inf>Co<inf>0.1</inf>Mn<inf>0.1</inf>O<inf>2</inf>/PVBL/Li solid-state batteries stably cycle 1,500 times at a current density of 180 mA g−1, and pouch batteries also exhibit an excellent electrochemical and safety performance. © 2023, The Author(s), under exclusive licence to Springer Nature Limited.

### RE193
- ZoteroKey: TR9GCPS2
- 相关性等级: A
- 发表年份: 2025
- 作者: Shin, W.; Kim, J.; Sun, J.; Hwang, J.; Kim, J.; Min, K.
- 标题: Surface orientation-dependent adhesion behavior in Na-cathode and solid-state electrolyte interfaces using machine learning interatomic potential
- 期刊: Journal of Power Sources
- DOI: 10.1016/j.jpowsour.2025.237670
- 摘要: The interfacial adhesion between the cathode and solid-state electrolyte (SSE) presents a critical hurdle in the advancement of all-solid-state sodium-ion batteries, directly impacting structural integrity and long-term cycling performance. This study investigates the adhesion characteristics of the cathode/SSE interface via Steered Molecular Dynamics (SMD) simulations, leveraging the accuracy of Machine Learning Interatomic Potentials (MLIP). Specifically, we selected Na<inf>3</inf>Zr<inf>2</inf>Si<inf>2</inf>PO<inf>12</inf> (NZSP) and O3-NaNi<inf>0</inf>.<inf>5</inf>Mn<inf>0</inf>.<inf>5</inf>O<inf>2</inf> as representative SSE and cathode materials, respectively, owing to their demonstrated chemical and electrochemical stability. Four distinct interfacial configurations were systematically constructed by pairing two crystallographically different surfaces from each material. MLIP-SMD simulations were employed to quantify interfacial adhesion by computing the maximum force, work of adhesion, and separation distance. The results reveal that the Cathode(100)/SSE(100) interface exhibits superior adhesion, characterized by a significantly increased separation distance and work of adhesion, compared to other configurations. These findings underscore the paramount influence of surface crystallographic orientation on the mechanical stability of the cathode-electrolyte interface, offering crucial insights for the rational design of mechanically robust interfaces in solid-state sodium-ion batteries. © 2025 Elsevier B.V.

### RE194
- ZoteroKey: IANXVDSJ
- 相关性等级: C
- 发表年份: 2025
- 作者: Shojaei, M.J.; Sivarajah, A.; Safdar, T.; Magdysyuke, O.V.; Leung, C.L.A.; Huang, C.
- 标题: Advanced battery cathode microstructure analysis through operando synchrotron X-ray tomography and super-resolution deep learning
- 期刊: Solid State Ionics
- DOI: 10.1016/j.ssi.2025.116818
- 摘要: Lithium ion batteries are pivotal for clean energy storage and mitigating climate change. In this study, we employ operando synchrotron X-ray computed tomography to investigate the dynamic evolution of battery cathode microstructure. We focus on tracking changes in porosity and pore size distribution at the microscale and cathode thickness at the macroscale during the lithiation and delithiation processes within a commercially configured battery. Image quality was enhanced using both conventional image processing methods and a Super-Resolution Convolutional Neural Network (SRCNN) model. Our findings revealed a slight increase in the cathode solid volume fraction and specific surface area as the battery transitioned from its pristine state to fully lithiated, followed by a reduction during delithiation. This behavior was attributed to the expansion of the cathode material and phase transitions during lithiation, which split larger pores into smaller ones, as evidenced by the increase in surface area. Cathode thickness also exhibited expansion during lithiation and contraction during delithiation. These results offer valuable insights into the structural changes that contribute to battery aging, helping researchers better understand how these different parameters change over time. This understanding is crucial for designing more durable and sustainable batteries in the future, both in terms of specific design and material selection, to enhance resistance during charge and discharge cycles to improve performance and longevity. © 2025 The Authors

### RE195
- ZoteroKey: 3QFR8WTK
- 相关性等级: D
- 发表年份: 2025
- 作者: Singh Rajput, A.S.; Das, M.; Kapil, S.
- 标题: Machine-learning-based optimization of hybrid electrochemical magnetorheological finishing process to achieve nano finishing on additively manufactured biomaterial
- 期刊: Advances in Materials and Processing Technologies
- DOI: 10.1080/2374068X.2025.2474327
- 摘要: Powder Bed Fusion-Laser Beam (PBF-LB) is a form of additive manufacturing that entails the incremental layering of materials to construct complex multi-layered structures. The precise comprehension of the temporal and spatial variations of the entire structure. Individual tracks, layers, and the molten pool are indispensable for regulating aberrant deposition patterns and fabricating targeted PBF-LB components. However, the PBF-LB fabricated parts’ poor surface quality is a significant challenge. The Hybrid Electrochemical Magnetorheological (H-ECMR) polishing technique integrates mechanical abrasion with electrochemical reactions to enhance the surface characteristics of parts created through additive manufacturing. Herein, the Magnetorheological (MR) is used as the polishing media, and its carrier medium is replaced with an electrolyte to enable an electrochemical reaction. In the present work, machine learning-based optimisation, i.e. Artificial Neural Network, is implemented to optimise the process parameters to attain maximum surface reduction. The average surface roughness (R<inf>a</inf>) value of 12.56 µm is lowered to 34.56 µm on the Ti-6Al-4 V polished surface at optimised process parameters. Furthermore, the electrochemical reaction between the workpiece and the electrolyte forms a dense and consistent oxide layer on the polished surface, increasing the corrosion resistance of the PBF-LB fabricated part. © 2025 Informa UK Limited, trading as Taylor & Francis Group.

### RE196
- ZoteroKey: BAWGBMAM
- 相关性等级: D
- 发表年份: 2006
- 作者: Singh, B.P.; Murthy, T.S.R.; Jayaraman, G.; Adikesavulu, A.K.; Malik, J.M.; Bhageria, S.C.; Khan, M.I.
- 标题: Effect of mercaptan sulphur on insulation performance of hvdc converter transformers
- 期刊: 
- DOI: 
- 摘要: It has been recently reported that a number of HVDC transformer failures are attributed to the presence of higher content of mercaptan sulphur in oil. The mercaptan sulphur reacts with the copper conductor and forms copper sulphide on the surface. These become the sites for initiation of partial discharges causing damage to the layers of paper in contact with the conductor. The copper sulphide thus formed also migrates to other layers of paper causing reduction in insulation resistivity. In order to study the above phenomena, several samples of paper insulated copper conductors impregnated with fresh transformer oil have been subjected to ageing at 105°C and 140°C up to 2000 hrs. The conductors are kept fully dipped in transformer oil with different mercaptan concentrations. The experiments were conducted with concentration of mercaptan up to 100 ppm. Different concentrations of mercaptan are achieved by adding either Mercaptobenzothiozole or standard mercaptan such as Octadecyl Mercaptan. The electrical properties of paper measured at regular interval of ageing include variation in tan δ, capacitance, surface resistance, volume resistivity, partial discharge inception, extinction and magnitude as well as A.C. breakdown voltage. The instruments used for chemical and metallurgical properties are Scanning Electron Microscope (SEM), Energy Dispersive Analysis of X-ray (EDAX), Electron Scanning Chemical Analyser (ESCA), Atomic Absorption Spectro Photometer (AAS) and Ion Chromotograph (IC) The degree of polymerization (DP) of paper was estimated as per IEC-60450. The electrical tests show a marginal variation in tan δ and resistivity. The metallurgical and chemical studies show the presence of copper and sulphur on the paper surface immediately in contact with copper conductor. The DP values of several paper samples analysed yield results between 430 and 840 suggesting a considerable degradation in mechanical strength of paper. The ESCA analysis of typical deposit on paper indicates the transfer of copper and sulphur from conductor to paper. It shows the energy peaks at 932 and 162 ev and mass concentrations of 5.67% and 2.07% corresponding to copper (2p) and sulphur (2p) respectively. Experiments were conducted with paper insulated copper conductor dipped in transformer oil with air and continuous N<inf>2</inf> bubbling through oil. Additional experiment was also carried out with N<inf>2</inf> blanketing in bath at 140°C with an inner pressure of 90 psi in stainless steel pressure vessel. The tests indicate partial deterioration of some of the properties.

### RE197
- ZoteroKey: I9FHTYNH
- 相关性等级: D
- 发表年份: 1989
- 作者: Stettiner, Y.
- 标题: An adaptive non-parametric estimation algorithm of an N dimensional PDF for a bates classifier application
- 期刊: 
- DOI: 10.1109/EEIS.1989.720152
- 摘要: A Bayesian classifier requires the knowledge of the conditional Probability Density Function (PDF) of the feature vector for all the possible classes. These PDFs are estimated from a manually classified database, an effort that becomes increasingly difficult as the dimension of the feature vector is going up and larger databases are required. In this paper, a non parametric algorithm capable of accurate estimation of continuous multi dimensional PDFs of arbitrary shape from a relatively small database is presented. It employs an N dimensional histogram with adaptive cell sizes that best fit the PDF's shape and the database size. In a second phase, the cells' boundaries are dithered and new histograms are accumulated and averaged. The result is an N dimensional surface that is accurate and smooth rather than having the staircase appearance typical of conventional histograms. The method was used in the design of a Voice-Operated-Switch (VOX) for SSB speech channels. © 1990 IEEE.

### RE198
- ZoteroKey: 8FSD6PTC
- 相关性等级: D
- 发表年份: 2024
- 作者: Stock, S.; Böhm, J.; Ank, M.; Rath, P.; Lienkamp, M.; Daub, R.
- 标题: Data-driven approaches for the fast formation of lithium-ion pouch cells using operando gassing analysis
- 期刊: Journal of Power Sources
- DOI: 10.1016/j.jpowsour.2024.234858
- 摘要: Formation is among the most time-intensive process steps during lithium-ion battery production due to complex electrochemical reactions. To reduce production costs, fast formation strategies are required that do not diminish the solid electrolyte interphase (SEI) and thus the cell quality. In this work, a novel approach to optimize formation based on inline gas analysis is presented. Critical potential ranges for SEI formation are revealed by coupling impedance analysis with gas volume measurement using a pouch cell with a gold wire reference electrode and a cell expansion bracket. Based on the gas evolution profile of 4 Ah NMC/graphite pouch cells, two formation strategies were derived that reduce the processing time from approx. 53.3 h to 5.3 h and 2.4 h. A comprehensive end-of-line (EOL) test, which included a 72 h calendar aging, C/3 capacity determination as well as EIS and DCIR measurements at 80%, 50%, and 20% SOC, showed no significant decrease in cell quality. The subsequent cycle life test revealed an 11.5% reduced mean cycle life for the 5.3 h formation protocol, and a 6.6% increased cycle life for the 2.4 h formation protocol, in relation to a common three-cycle reference protocol. Finally, early cycle life prediction was performed to enable a rapid evaluation of the cell quality using the first 50 cycles from cycle life testing only. A mean test accuracy of 7.4% was achieved when using multiple input features from the EOL test and early cycling. The results highlight the great potential of data-driven approaches to optimize formation strategies and accelerate process development in battery production. © 2024 The Authors

### RE199
- ZoteroKey: N5SSQVZK
- 相关性等级: A
- 发表年份: 2025
- 作者: Sun, J.; Song, J.; Kim, J.; Jeong, J.; Kim, E.; Kim, J.; Park, T.; Min, K.
- 标题: Cation-disordered high-entropy garnet structures as solid-state electrolytes for all-solid-state batteries: machine learning-driven discovery
- 期刊: ACS Applied Materials & Interfaces
- DOI: 10.1021/acsami.5c09935
- 摘要: Exploring the vast chemical space of high-entropy (HE) solid-state electrolytes (SSEs) has become a highly active area of battery studies owing to the exceptional performance of all-solid-state batteries (ASSBs) with higher energy density and improved safety. The compositional complexity and extensive chemical space inherent to HE SSEs pose significant challenges for their investigation via conventional methodologies such as experimental approaches and density functional theory (DFT) calculations. In this study, we propose a novel material screening methodology aimed at accelerating the exploration of promising HE SSEs while maintaining reasonable computational costs and efficiency. Specifically, we introduce a machine learning (ML)-based screening framework to evaluate 4348 cation-disordered high-entropy (CDHE) garnet-type SSE candidates derived from the well-known Li<inf>7</inf>La<inf>3</inf>Zr<inf>2</inf>O<inf>12</inf>structure. First, the ML-based surrogate model was incorporated to screen electron-conducting (bandgap (E<inf>g</inf>) < 1 eV) and thermodynamically unfavorable (energy above the convex hull (E<inf>hull</inf>) > 0.040 eV/atom). Second, the crystal Hamiltonian graph neural network (CHGNet), a recently developed machine learning interatomic potential, was adapted to find the most stable atomic configuration of each composition with the following further DFT relaxations. Third, the CHGNet potential was fine-tuned on the CDHE garnet-type materials. Then, the elastic properties were calculated with retrained CHGNet to confirm whether the candidate materials could suppress dendrite formation and exhibit interfacial stability. Finally, molecular dynamics (MD) simulations equipped with fine-tuned CHGNet potential were conducted to investigate the lithium diffusion characteristics of CDHE garnet-type materials, resulting in the confirmation of three promising CDHE garnet-type candidates with ionic conductivities exceeding 10–4S/cm at room temperature. © 2025 American Chemical Society

### RE200
- ZoteroKey: HHW42UUI
- 相关性等级: B
- 发表年份: 2022
- 作者: Sun, Q.; Xiang, Y.; Liu, Y.; Xu, L.; Leng, T.; Ye, Y.; Fortunelli, A.; Goddard III, W.A.; Cheng, T.
- 标题: Machine learning predicts the X-ray photoelectron spectroscopy of the solid electrolyte interface of lithium metal battery
- 期刊: Journal of Physical Chemistry Letters
- DOI: 10.1021/acs.jpclett.2c02222
- 摘要: X-ray photoelectron spectroscopy (XPS) is a powerful surface analysis technique widely applied in characterizing the solid electrolyte interphase (SEI) of lithium metal batteries. However, experiment XPS measurements alone fail to provide atomic structures from a deeply buried SEI, leaving vital details missing. By combining hybrid ab initio and reactive molecular dynamics (HAIR) and machine learning (ML) models, we present an artificial intelligence ab initio (AI-ai) framework to predict the XPS of a SEI. A localized high-concentration electrolyte with a Li metal anode is simulated with a HAIR scheme for ∼3 ns. Taking the local many-body tensor representation as a descriptor, four ML models are utilized to predict the core level shifts. Overall, extreme gradient boosting exhibits the highest accuracy and lowest variance (with errors ≤ 0.05 eV). Such an AI-ai model enables the XPS predictions of ten thousand frames with marginal cost. © 2022 American Chemical Society.
