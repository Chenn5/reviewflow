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

### RE001
- ZoteroKey: ES9GC7GQ
- 相关性等级: C
- 发表年份: 2024
- 作者: Adenusi, H.; Passerini, S.
- 标题: Lithium batteries – lithium secondary batteries – Li-ion battery | ionic liquid electrolytes
- 期刊: 
- DOI: 
- 摘要: Lithium-ion battery technology poses safety issues due to the inherent incompatibility and flammability of the organic solvent-based liquid electrolytes. Ionic liquids have emerged as ideal materials that can supersede such solvents due to their unique physicochemical properties and propensity for rational design; they are integral for the development of lithium-ion batteries with superior safety, lifetime and performance. In this chapter, we present the recent advances of ionic liquid electrolytes for lithium-ion batteries outlining their functional structure, physicochemical properties and use case for post-lithium batteries. Lastly, we provide an outlook for the optimization of ionic liquid-based electrolytes utilizing computational models, machine learning methods and advanced operando experiments. © 2025 Elsevier Inc. All rights are reserved, including those for text and data mining, AI training, and similar technologies.

### RE002
- ZoteroKey: SS5IX6RM
- 相关性等级: D
- 发表年份: 2019
- 作者: Afshari, E.; Amirabadi, M.
- 标题: Single-stage multiport capacitive-link universal power converter as a solid-state transformer for nanogrid and microgrid applications
- 期刊: 
- DOI: 10.1109/APEC.2019.8722056
- 摘要: This paper presents a single-stage capacitive-ac-link multiport power converter, which can function as an interface for interconnection of different types of sources and loads, dc or ac, in multi-input/multi-output systems and solid-state transformer (SST) applications. The proposed single-stage converter topology can actively manage the power flow between the sources and loads. This converter transfers the energy through a small high frequency capacitive-ac-link, which eliminates the need for electrolytic capacitors. If galvanic isolation is required a compact high frequency transformer can be added to the link. In this paper, a multiport system with a three-phase ac input source, one three-phase ac load, one photovoltaic (PV) source, and one battery energy storage system is considered to investigate and study different power flow scenarios in the proposed converter. The simulation and experimental results verify the promising features of the proposed single-stage topology as a multiport converter. © 2019 IEEE.

### RE003
- ZoteroKey: 3P2QNBXF
- 相关性等级: D
- 发表年份: 2025
- 作者: Ali, M.; Svaluto-Moreolo, M.S.; Nadal, L.; Vílchez, F.J.; Fábrega, J.M.
- 标题: Performance improvement of directly modulated VCSEL-based BVT via optical SSB filter and time-delay neural network
- 期刊: 
- DOI: 10.1109/ICMLCN64995.2025.11140060
- 摘要: In the rapidly evolving landscape of optical fiber communication, achieving high performances in short to long reach transmission systems is paramount. Particularly, for addressing the challenges posed by future networks, bandwidth/bi-trate variable transceiver (BVT) based on directly modulated (DM) vertical cavity surface-emitting lasers (VCSELs) represents an attractive and efficient solution. This paper presents an approach that combines optical single sideband (SSB) filtering at the transmitter and time delay neural network (TDNN) at the receiver to enhance the performance of VCSEL-based BVT. We investigated the effects of DM VCSELs' chirp characteristics on signal integrity. By using its ability to represent complex time-varying signals, the proposed TDNN successfully compensates for the inherent chirp in DM VCSELs, improving signal quality and lowering bit error rates (BERs). Using an optical SSB filter simultaneously reduces the effects of chromatic dispersion. Our results demonstrate that the combination of a 20 GHz bandwidth SSB filter and a trained TDNN model with a correlation coefficient of 0.9875 provides capacities in the 80-53 Gb/s range, at the BER of 4.62•10-3, for short-to-medium-reach transmission networks with fiber lengths up to 40 km. © 2025 IEEE.

### RE004
- ZoteroKey: BYDEG2NR
- 相关性等级: D
- 发表年份: 2024
- 作者: Almazrouei, M.; Park, S.; Houck, M.; De Volder, M.; Hochgreb, S.; Boies, A.
- 标题: Synthesis pathway of layered-oxide cathode materials for lithium-ion batteries by spray pyrolysis
- 期刊: ACS Applied Materials & Interfaces
- DOI: 10.1021/acsami.4c06503
- 摘要: We report the synthesis of LiCoO<inf>2</inf> (LCO) cathode materials for lithium-ion batteries via aerosol spray pyrolysis, focusing on the effect of synthesis temperatures from 600 to 1000 °C on the materials’ structural and morphological features. Utilizing both nitrate and acetate metal precursors, we conducted a comprehensive analysis of material properties through X-ray diffraction (XRD), Raman spectroscopy, thermogravimetric analysis (TGA), and scanning electron microscopy (SEM). Our findings reveal enhanced crystallinity and significant oxide decomposition within the examined temperature range. Morphologically, nitrate-derived particles exhibited hollow, spherical shapes, whereas acetate-derived particles were irregular. Guided by high-temperature X-ray diffraction (HT-XRD) data, the formation of a layered LCO oxide structure, with distinct spinel Li<inf>2</inf>Co<inf>2</inf>O<inf>4</inf> and layered oxide LCO phases was shown to emerge at different annealing temperatures. Optimally annealed particles showcased well-defined layered structures, translating to high electrochemical performance. Specifically, nitrate-based particles annealed at 775 °C for 1 h demonstrated initial discharge capacities close to 179 mAh/g, while acetate-based particles, annealed at 750 °C for 3 h, achieved 136 mAh/g at a 0.1C discharge rate. This study elucidates the influence of synthesis conditions on LCO cathode material properties, offering insights that advance high throughput processes for lithium-ion battery materials synthesis. © 2024 The Authors. Published by American Chemical Society.

### RE005
- ZoteroKey: C6U47KFS
- 相关性等级: D
- 发表年份: 2023
- 作者: Amit, K.; Assam, A.; Raj, A.
- 标题: Pressure-flow characteristics of a microchannel combining super-hydrophobicity and wall compliance
- 期刊: Microfluidics and Nanofluidics
- DOI: 10.1007/s10404-023-02672-1
- 摘要: Drag is a major concern in microfluidic devices impacting flow stability, energy efficiency, and fluid flow control. Minimizing drag enhances performance and efficiency in various applications, such as flow stabilization microdevices, microvalves, and micropumps. Often, superhydrophobicity is utilized for drag-reduction applications. However, superhydrophobic surfaces tend to fail at higher Reynolds numbers. This paper investigates the pressure-flow characteristics of a microchannel having a superhydrophobic bottom wall with embedded air-cavities, and a deformable top membrane, both numerically and theoretically. The aim is to understand fluid flows in the deformable superhydrophobic microchannel and leverage its water-repellent property and deformability both together to reduce drag while maintaining the durability of the superhydrophobic wall. Two-way fluid–structure interaction (FSI) and unsteady volume of fluid (VOF) methods are employed for fluid–solid boundary and liquid–air interface at ridge-cavity, respectively. A novel theoretical model has been developed for the pressure-flow characteristics of a microchannel with a deformable top and superhydrophobic bottom wall. The theoretical and numerical results for pressure drop across the microchannel have shown a good agreement with a maximum deviation of 6.69%. Four distinct types of microchannels viz, smooth (S) (rigid non-textured), smooth with deformable top (SDT), smooth with superhydrophobic bottom (SSB), and smooth with superhydrophobic bottom and deformable top wall (SSBDT) have been investigated for the comparison of their pressure-flow characteristics. The Poiseuille Number (fRe) for SSBDT microchannel is found to be lowest with an average of 18.7% and a maximum of 23.5% lower than S microchannel at Re = 60. Up to 48.59% of reduction in pressure drop was observed for the SSBDT microchannel as compared to smooth (S) microchannel of the same dimensions. Furthermore, critical Reynolds Number (Re<inf>critical</inf>) (at which the air–water interface breaks and super-hydrophobicity vanishes) was found to be ~ 20% higher for the SSBDT microchannel compared to the SSB microchannel. Thus, the wall compliance in the SSBDT microchannel is found to increase the capability to sustain the super-hydrophobicity at higher Re numbers. The proposed approach for drag reduction in microchannel can be vital to enhance the efficiency and capability of numerous microdevices needing high Reynolds number flows, such as high throughput cell sorters, microvalves, and micropumps. © 2023, The Author(s), under exclusive licence to Springer-Verlag GmbH Germany, part of Springer Nature.

### RE006
- ZoteroKey: 24KE6WAP
- 相关性等级: A
- 发表年份: 2025
- 作者: An, Y.; Hu, T.; Pang, Q.; Xu, S.
- 标题: Observing Li nucleation at the Li metal-solid electrolyte interface in all-solid-state batteries
- 期刊: ACS Nano
- DOI: 10.1021/acsnano.5c00816
- 摘要: Benefiting from the significantly improved energy density and safety, all-solid-state lithium batteries (ASSLBs) are considered to be one of the most promising next-generation energy technologies. Their practical applications, however, are strongly impeded by Li dendrite formation. Despite this recognized challenge, a comprehensive understanding of the Li dendrite nucleation and formation mechanism remains elusive. In particular, the initial locations of Li dendrite formation are still ambiguous: do Li clusters form directly at the Li anode surface, inside the bulk solid electrolyte (SE), or within the solid-electrolyte interphase (SEI)? Here, based on the deep-potential molecular dynamics simulations combined with enhanced sampling techniques, we investigate the atomic-level mechanism of Li cluster nucleation and formation at the Li anode/SE interface. We observe that an isolated Li cluster initially forms inside the SEI between the Li<inf>6</inf>PS<inf>5</inf>Cl SE and the Li metal anode, located ∼1 nm away from the Li anode/SEI boundary. The local electronic structure of the spontaneously formed SEI is found to be a key factor enabling the Li cluster formation within the SEI, in which a significantly decreased band gap could facilitate electronic conduction through the SEI and reduce Li+ ions to metallic Li atoms therein. Our work provides atomic-level insights into Li-dendrite nucleation at anode/SE interfaces in ASSLBs and could guide future design for developing Li-dendrite-inhibiting strategies. © 2025 American Chemical Society.

### RE007
- ZoteroKey: UWV2FW79
- 相关性等级: B
- 发表年份: 2025
- 作者: An, Y.; Pang, Q.
- 标题: Corner-sharing PS4–BS4Modes facilitate fast ion conduction in lithium thioborophosphate iodide glassy solid electrolytes
- 期刊: Journal of Physical Chemistry Letters
- DOI: 10.1021/acs.jpclett.5c02267
- 摘要: The amorphous nature and absence of grain boundaries in glassy solid electrolytes (GSEs) make them highly attractive for applications in all-solid-state lithium batteries (ASSLBs), leading candidates for next-generation energy storage technologies. A recently developed lithium thioborophosphate iodide GSE, composed of 30Li<inf>2</inf>S-25B<inf>2</inf>S<inf>3</inf>-45LiI-5P<inf>2</inf>S<inf>5</inf>(LBPSI), has demonstrated excellent room-temperature ionic conductivity and low activation energy. Despite this exciting finding, the underlying mechanism behind this ultrafast ion transport remains ambiguous. Here, we accurately fine-tune the foundational MACE-MP-0 model and perform large-scale machine learning molecular dynamics simulations to investigate the structural and ion dynamics in LBPSI GSE. Our results reveal that B<inf>2</inf>S<inf>3</inf>glass formers primarily form multibridged B<inf>x</inf>S<inf>y</inf>long-chain networks that impede Li+conduction. In contrast, P<inf>2</inf>S<inf>5</inf>gives rise to monotetrahedral PS<inf>4</inf>3–and ditetrahedral P<inf>2</inf>S<inf>7</inf>4–, which engage in distinctive corner-sharing modes with BS<inf>4</inf>5–tetrahedra, effectively disrupting the B<inf>x</inf>S<inf>y</inf>chains and enhancing Li+mobility. Furthermore, the polyhedral anion rotations of PS<inf>4</inf>3–and BS<inf>4</inf>5–in the corner-sharing PS<inf>4</inf>–BS<inf>4</inf>motifs further promote fast Li+conduction. © 2025 American Chemical Society

### RE008
- ZoteroKey: IE4MI7BK
- 相关性等级: C
- 发表年份: 2022
- 作者: Anderson, E.; Jonderian, A.; Khaliullin, R.Z.; McCalla, E.
- 标题: Combinatorial study of the Li-La-Zr-O system
- 期刊: Solid State Ionics
- DOI: 10.1016/j.ssi.2022.116087
- 摘要: Lithium-stuffed garnets based on Li<inf>7</inf>La<inf>3</inf>Zr<inf>2</inf>O<inf>12</inf> (LLZO) have attracted a lot of attention as candidate electrolytes for all-solid lithium batteries. Doping studies have shown that substitutions will induce lithium vacancies and convert the structure from tetragonal to cubic and greatly increase ionic conductivity. However, the impacts of structure and composition have not been fully decoupled. Herein, we systematically study over 700 samples from the Li-La-Zr-O composition space to produce phase stabilities over the entire pseudoternary for the first time. The results obtained for samples made at 900 °C show that the pyrochlore phase La<inf>2</inf>Zr<inf>2</inf>O<inf>7</inf>, previously only known to exist at its formal composition in the Li-La-Zr-O system, is in fact part of a large lithium containing solid solution region extending well into the pseudoternary. Furthermore, the LLZO phase of highest interest is also a solid solution with the cubic phase representing a very small region on the lithium-deficient side of Li<inf>7</inf>La<inf>3</inf>Zr<inf>2</inf>O<inf>12</inf> such that it is nearly impossible to synthesize the cubic phase in the Li-La-Zr-O system without the presence of the detrimental pyrochlore phase. We also show that the cubic phase here has only marginally higher bulk conductivity than the tetragonal phase, indicating that the structural change to cubic, though necessary, is not sufficient to yield the large improvements in conductivity seen in doping studies in the literature. We also demonstrate that secondary phases can help improve the grain boundary conductivity, as we reported previously in perovskite La-Li-Ti-O materials. © 2022

### RE009
- ZoteroKey: D55XI6G5
- 相关性等级: B
- 发表年份: 2024
- 作者: Anderson, E.; Zolfaghar, E.; Jonderian, A.; Khaliullin, R.Z.; McCalla, E.
- 标题: Comprehensive dopant screening in Li7La3Zr2O12 garnet solid electrolyte
- 期刊: Advanced Energy Materials
- DOI: 10.1002/aenm.202304025
- 摘要: Promising Li<inf>7</inf>La<inf>3</inf>Zr<inf>2</inf>O<inf>12</inf> (LLZO) garnet electrolytes for solid Li batteries are highly sensitive to doping to modify performance. Herein, LLZO samples with 59 different elemental dopants are synthesized with substitutions on each of the 3 sites (177 total materials). Many potential dopants successfully integrate into the LLZO garnet crystal structure (either cubic or tetragonal), while doping on the optimum site predicted from either previous DFT calculations or the far cheaper bond valence calculations promotes the cubic phase. Room temperature ionic conductivities of up to 1.2 × 10−3 S cm−1 are achieved demonstrating the quality of materials made in high-throughput here, and 36 different dopants yield a >10x improvement in conductivity over undoped LLZO. This opens up dramatically the playground for new garnet materials. Other important metrics for electrolytes are also screened systematically. Electronic conductivity is generally suppressed with doping, though certain dopants need to be avoided as they enhance the risk of dendrite formation. The electrochemical stability window of the doped LLZO samples is also screened carefully and shows tunability with certain dopants improving the high voltage stability while others help at low voltage. The results will therefore serve to guide rational codoping studies to combine the benefits of various dopants. © 2024 The Authors. Advanced Energy Materials published by Wiley-VCH GmbH.

### RE010
- ZoteroKey: SKPPJQ46
- 相关性等级: D
- 发表年份: 2014
- 作者: Angmo, D.; Espinosa, N.; Krebs, F.
- 标题: Indium tin oxide-free polymer solar cells: toward commercial reality
- 期刊: Green energy and technology
- DOI: 
- 摘要: Polymer solar cell (PSC) is the latest of all photovoltaic technologies which currently lies at the brink of commercialization. The impetus for its rapid progress in the last decade has come from low-cost high throughput production possibility which in turn relies on the use of low-cost materials and vacuum-free manufacture. Indium tin oxide (ITO), the commonly used transparent conductor, imposes the majority of the cost of production of PSCs, limits flexibility, and is feared to create bottleneck in the dawning industry due to indium scarcity and the resulting large price fluctuations. As such, finding a low-cost replacement of ITO is widely identified to be very crucial for the commercial feasibility of PSCs. In this regard, a variety of nanomaterials have shown remarkable potential matching up to and sometimes even surpassing the properties of ITO. This chapter elaborates the recent developments in ITO replacement which include, but are not limited to, the use of nanomaterials such as metal nanogrids, metal nanowires, carbon nanotubes, and graphene. The use of polymers and metals as replacement to ITO are described as well. Finally, recent progress in large-scale experiments on ITO-free PSC modules is also presented. © Springer-Verlag London 2014.

### RE011
- ZoteroKey: G75Q7FXB
- 相关性等级: D
- 发表年份: 2025
- 作者: Asemian, G.; Amini, M.; Kantarci, B.; Erol-Kantarci, M.
- 标题: DT-DDNN: a physical layer security attack detector in 5G RF domain for CAVs
- 期刊: IEEE Transactions on Vehicular Technology
- DOI: 10.1109/TVT.2025.3601032
- 摘要: The Synchronization Signal Block (SSB) is a fundamental component of the 5G New Radio (NR) air interface, crucial for the initial access procedure of Connected and Automated Vehicles (CAVs), and serves several key purposes in the network's operation. However, due to the predictable nature of SSB transmission, including the Primary and Secondary Synchronization Signals (PSS and SSS), jamming attacks are critical threats. These attacks, which can be executed without requiring high power or complex equipment, pose substantial risks to the 5G network, particularly as a result of the unencrypted transmission of control signals. Leveraging RF domain knowledge, this work presents a novel deep learning-based technique for detecting jammers in CAV networks. Unlike the existing jamming detection algorithms that mostly rely on network parameters, we introduce a double-threshold deep learning jamming detector by focusing on the SSB. The detection method is focused on RF domain features and improves the robustness of the network without requiring integration with the pre-existing network infrastructure. By integrating a preprocessing block that extracts PSS correlation and energy per null resource elements (EPNRE) characteristics, our method distinguishes between normal and jammed received signals with high precision. Additionally, by incorporating of Discrete Wavelet Transform (DWT), the efficacy of training and detection are optimized. A double-threshold double Deep Neural Network (DT-DDNN) is also introduced to the architecture complemented by a deep cascade learning model to increase the sensitivity of the model to variations of signal-to-jamming noise ratio (SJNR). Results show that the proposed method achieves 96.4% detection rate in extra low jamming power, i.e., SJNR between 15 to 30 dB which outperforms the single threshold DNN design with 86.0% detection rate and unprocessed IQ sample DNN design with 83.2% detection rate. Ultimately, the performance of DT-DDNN is validated through the analysis of real 5G signals obtained from a practical testbed, demonstrating a strong alignment with the simulation results. © IEEE. 2025 IEEE.

### RE012
- ZoteroKey: JS8MHULR
- 相关性等级: A
- 发表年份: 2023
- 作者: Asheri, A.; Fathidoost, M.; Glavas, V.; Rezaei, S.; Xu, B.-X.
- 标题: Data-driven multiscale simulation of solid-state batteries via machine learning
- 期刊: Computational Materials Science
- DOI: 10.1016/j.commatsci.2023.112186
- 摘要: The battery cell performance is determined by electro-chemo-mechanical mechanisms on different length scales. Though there exist multi-field multiscale simulation frameworks, the high computation cost prevents their wide application. It is even more challenging when it comes to all-solid-state batteries where the influence of the interface damage and delamination between the solid electrolyte and cathode active material plays a critical role in cell performance and degradation. In this contribution, we propose a novel multiscale strategy based on large datasets and machine learning. Thereby a large dataset of simulations is obtained at the microscale for electrolyte-active material two-phase representative elements by employing a coupled chemo-mechanical model with varying materials and state variables. The data is then used to train a surrogate model based on a neural network. The surrogate model is capable of predicting the microscopic behavior with respect to the theories and thermodynamics law but much more efficient to access soon after it is trained sufficiently well. The surrogate model is then employed in the multi-field two-level framework to predict the cell performance, particularly the impact of interface damage on the capacity loss. By comparing it with the original multi-field two-level simulation results, the data-driven multiscale strategy is shown to be promising with high accuracy and efficiency, demonstrating the large potential of data-driven multiscale simulations for lithium-ion battery design. © 2023 Elsevier B.V.

### RE013
- ZoteroKey: M97CYBGU
- 相关性等级: B
- 发表年份: 2019
- 作者: Aykol, M.; Kim, S.; Hegde, V.I.; Kirklin, S.; Wolverton, C.
- 标题: Computational evaluation of new lithium-3 garnets for lithium-ion battery applications as anodes, cathodes, and solid-state electrolytes
- 期刊: Physical Review Materials
- DOI: 10.1103/PhysRevMaterials.3.025402
- 摘要: In this work, we explore a set of new garnet oxide structures that can be used as an anode, cathode or solid-electrolyte in lithium-ion batteries (LIBs) using high-throughput density functional theory. We tested around 180 combinations of elemental substitutions for the dodecahedral X sites and octahedral Y sites in the Li3X3Y2O12 type garnet structure and identified 19 stable (i.e., on the convex hull) and 11 nearly stable (i.e., within 50 meV/atom of the convex hull) Li3 garnets with respect to decomposition to other stable phases in the Open Quantum Materials Database in the respective four-dimensional Li-X-Y-O chemical spaces. Our high-throughput screening strategy allows us to elucidate rules for garnet stability in terms of the ionic radii of the constituent elements. We evaluated the electrochemical window of these new, stable/nearly stable Li3-garnet compounds and classify each for potential applications as an anode, cathode, or solid-state electrolyte to be used in LIBs. Finally, Li+ ion diffusivity is calculated for the representative Li3Nd3W2O12 model system. The results we present here are expected to serve as a guideline for designing new garnet oxides for Li-ion battery applications. © 2019 American Physical Society.

### RE014
- ZoteroKey: AKHTHKAU
- 相关性等级: B
- 发表年份: 2026
- 作者: Bai, H.; Wang, X.; Gan, Y.; Zhao, X.; Jin, H.; Wang, G.; Kang, G.; Chen, W.
- 标题: Evaluation of life-cycle state of health for solid-state lithium batteries using a hybrid LSTM model
- 期刊: International Journal of Fatigue
- DOI: 10.1016/j.ijfatigue.2025.109323
- 摘要: Accurate prediction of the state of health (SOH) for solid-state lithium batteries (SSLBs) is essential to ensure their reliability and efficient operation, particularly given the limited reports on evaluating SOH across the whole life cycle. To address this gap, this study employs deep-learning methods to evaluate the SOH and conduct the life cycle assessment of three types of SSLBs: polyethylene oxide (PEO)-based, lithium aluminum titanium phosphate (LATP)-based and gel electrolyte (GE)-based systems. A hybrid model is proposed, integrating ​​long short-term memory networks to capture principal degradation trends and ​variational mode decomposition​ to eliminate high-frequency noise within health indicators, thereby enhancing the model’s capability to characterize nonlinear features. To optimize hyperparameters, a Particle Swarm Enhanced Sparrow Search Algorithm is developed, which introduces a challenger population and refined optimization strategies to improve global search capabilities and accelerate convergence. It effectively handles complex scenarios including curve instabilities, accelerated fatigue failure and knee points (KPs), while maintaining R2 above 0.91 and constraining MSE below 0.6. Several conclusions can be finally summarized: The GE batteries exhibit complex failure behavior with significant late-stage instabilities, rendering their SOH prediction more challenging, while the PEO batteries display stable cycling performance and prolonged life; However, the PEO batteries’ late-stage prediction accuracy is notably affected by KPs. In contrast, the LATP system presents consistently “smooth” capacity curves; we also observe the microstructural short crack propagation induced by high current charge–discharge significantly accelerates capacity’s fading process. Finally, a Paris Law-like behavior is established based on the capacity-cyclic number relationship in terms of current for solid-state lithium batteries. © 2025 Elsevier Ltd.

### RE015
- ZoteroKey: 6YP7UDBE
- 相关性等级: B
- 发表年份: 2023
- 作者: Bansal, P.; Li, Y.
- 标题: Multiphysics-informed machine learning for mechanical-induced degradation of silicon anode
- 期刊: 
- DOI: 10.1115/IMECE2023-113404
- 摘要: Silicon (Si) anode based lithium-ion batteries (LIBs) are being developed and used in various portable electronic technologies because of their better life cycle performance and safety. These Si anode based LIBs also provide a better capacity due to the unique intercalating mechanisms of lithium (Li) into Si. However, due to this unique mechanism, volumetric changes upto 300% have been observed in these batteries that leads to the development of internal stresses in the Si anode which ultimately results in cracking and delamination in it. These two cracking and delamination failure modes along with the growth of the solid electrolyte interface (SEI) on the exposed surface of Si anode leads to loss in the overall capacity of the battery. The capacity degradation can be simulated using FE models but these models take a long time to run and are computationally expensive. Hence, in this study, we develop a physics-informed machine learning technique for the capacity degradation of the Si anode based LIBs. 3D finite element (FE) models are built to understand the volumetric stresses induced cracking and delamination along with the capacity loss due to the growth of the SEI layer. The outputs from these FE models are then used to train the Gaussian process regression (GPR) surrogate model which can be used for the design of LIBs towards application-oriented properties such as high energy storage, fast charging or optimal life time by quickly and accurately predicting the capacity degradation in the battery. © 2023 American Society of Mechanical Engineers (ASME). All rights reserved.

### RE016
- ZoteroKey: RWY9XWQJ
- 相关性等级: B
- 发表年份: 2023
- 作者: Bansal, P.; Li, Y.
- 标题: Multiphysics-informed machine learning for battery design and health monitoring
- 期刊: 
- DOI: 10.1115/DETC2023-117113
- 摘要: Current Lithium-ion battery (LIBs) designs are nearing the end of their performance capabilities. As the application and demand on these LIBs are growing continuously, there is also a need for continuous innovation both in the area of battery design and the area of battery state of health (SoH) monitoring. Using a silicon (Si) anode instead of a traditionally used graphite electrode allows an increase in the performance of existing LIBs. However, this increased performance comes at the cost of large stresses that develop in the anode as a result of large volumetric changes due to the unique alloying mechanism of the Lithium (Li) into the Si during the battery cycling. These volumetric stresses cause the development of cracks within the Si anode and delamination of the anode from the substrate, which leads to the capacity loss in the battery along with the growth of solidelectrolyte interface (SEI) on the exposed surfaces of the anode. In this study, we develop a physics-informed machine learning (PIML) model to monitor the SoH of the battery based on the output of these coupled failure modes of Si. 3D finite element (FE) models are built to explore how the large volumetric changes cause cracking and delamination in Si and how the SEI growth on the resultant exposed interfaces leads to the degradation of the battery. The outputs of these FE simulations will finally be used to train multiple Gaussian process regression (GPR) models, which combine together to estimate the SoH of the battery under the interactive effects of the studied failure modes. From the results of the study, it is evident that the developed PIML model which uses the output of LIB FE models, which include coupled failure modes, can be used to efficiently (using only 11.4% of charging time) estimate the SoH of the battery with reasonable accuracy (3.04% error). © 2023 American Society of Mechanical Engineers (ASME). All rights reserved.

### RE017
- ZoteroKey: GAXNZPEW
- 相关性等级: B
- 发表年份: 2017
- 作者: Baral, A.K.; Tsur, Y.
- 标题: Impedance spectroscopy of Gd-doped ceria analyzed by genetic programming (ISGP) method
- 期刊: Solid State Ionics
- DOI: 10.1016/j.ssi.2017.04.003
- 摘要: This work presents the distribution function of relaxation time (DFRT) analysis of Gd doped ceria (GDC) and cobalt co-doped GDC prepared by precipitation method. Ionic transport properties and grain-boundary phenomena are discussed thoroughly based on the DFRT. The impedance results, especially the bulk and grain-boundary conductivities (σ<inf>b</inf> and σ<inf>gb</inf>) and activation energies (E<inf>b</inf> and E<inf>gb</inf>) obtained from the ISGP, are compared with the values obtained from the Equivalent Circuit Model. Grain boundary space charge (SC) effects discussed so far in the literature, generally do not consider the defect interaction between the oxygen vacancies and acceptor dopants in ceria and other oxide ion conductors. However, ISGP study clearly evidence the co-existence of SC effect and defect association in grain boundary regions, and both contribute to the grain boundary resistance (R<inf>gb</inf>) at lower temperatures. The effect of sintering aid (Co) on the grain boundary activity is discussed considering both phenomena. Lower sintering temperature of the samples results in a relatively smaller grain boundary potential (Ф(0)) i.e., 0.15, 0.17 and 0.19V at 300°C in 0, 1 and 3mol% Co co-doped GDC, respectively. © 2017 Elsevier B.V.

### RE018
- ZoteroKey: 9UDCFK2E
- 相关性等级: B
- 发表年份: 2025
- 作者: Barman, S.; Sarkar, U.
- 标题: Screening of potential candidates for solid electrolyte interphase materials for lithium-ion batteries through a data-driven approach
- 期刊: Physical Chemistry Chemical Physics
- DOI: 10.1039/d5cp02726h
- 摘要: Material property prediction through machine learning has emerged as a revolutionary approach for diminishing hardships in the design of optimal materials for practical applications. Herein, we used a machine learning approach to refine over 11 664 solid electrolyte interphase materials and identified potential candidates in terms of chemical stability at the molecular level, solvation energy and ease of synthesis, thereby obtaining insights for discoveries of new effective optimal interphase materials for lithium-ion batteries. The predicted accuracy of chemical reactivity parameters and solvation energy was in the range of 86.7-91.3% by uncovering atomistic input features. Dipole moments, number of heteroatoms, NHOH count, heavy atom count, number of hydrogen acceptors and donors, several surface area descriptors (PEOE_VSA1, PEOE_VSA4, SMR_VSA6, SMR_VSA10, EState_VSA10, VSA_EState1, VSA_EState2), kappa index (kappa1), and functional groups (fr_ketone, fr_alkyl_halide, fr_nitro), etc. have been identified as key factors influencing solvation energy and chemical reactivity, offering critical guidance for screening the materials. These insights enable the strategic selection of SEI materials with chemical stabilities that effectively impact dendrite formation, thereby having the potential to enhance the performance and longevity of electrochemical systems. For the ideal identified candidates that have solid electrolyte interphase-affecting characteristics, the predicted property values perfectly align with the actual values. The predicted solvation energy, chemical hardness, and electrophilicity index are in the ranges of 1.433-5.677 kcal mol−1, 10.796-17.530, and 0.270-0.390, respectively, along with a low synthetic accessible score of 1.219-2.260. Non-ideal materials with the predicted solvation energy, chemical hardness, electrophilicity index and synthetic accessibility score are in the ranges of 85.354-300.982 kcal mol−1, 1.820-4.005, 2.030-4.823, and 4.002-7.422, respectively, demonstrating the model's robustness for reliable prediction, along with poor solid electrolyte interphase-suppressing characteristics. The most intriguing feature of our work is the molecules containing the elements fluorine, nitrogen and carbon, which define stable SEI candidates, while sulphur, oxygen, nitrogen, and carbon-containing molecules reduce the stable SEI formation capability. This result highlights a robust workflow that can guide the future discovery of materials through property optimization, particularly for dendrite suppression. © 2025 The Royal Society of Chemistry.

### RE019
- ZoteroKey: VYWT9RAH
- 相关性等级: A
- 发表年份: 2023
- 作者: Bekaert, L.; Akatsuka, S.; Tanibata, N.; de Proft, F.; Hubin, A.; Mamme, M.H.; Nakayama, M.
- 标题: Increasing the sodium metal electrode compatibility with the Na3PS4 solid-state electrolyte through heteroatom substitution
- 期刊: ChemSusChem
- DOI: 10.1002/cssc.202300676
- 摘要: Rechargeable batteries are essential to the global shift towards renewable energy sources and their storage. At present, improvements in their safety and sustainability are of great importance as part of global sustainable development goals. A major contender in this shift are rechargeable solid-state sodium batteries, as a low-cost, safe, and sustainable alternative to conventional lithium-ion batteries. Recently, solid-state electrolytes with a high ionic conductivity and low flammability have been developed. However, these still face challenges with the highly reactive sodium metal electrode. The study of these electrolyte-electrode interfaces is challenging from a computational and experimental point of view, but recent advances in molecular dynamics neural-network potentials are finally enabling access to these environments compared to more computationally expensive conventional ab-initio techniques. In this study, heteroatom-substituted Na<inf>3</inf>PS<inf>3</inf>X<inf>1</inf> analogues, where X is sulfur, oxygen, selenium, tellurium, nitrogen, chlorine, and fluorine, are investigated using total-trajectory analysis and neural-network molecular dynamics. It was found that inductive electron-withdrawing and electron-donating effects, alongside differences in heteroatom atomic radius, electronegativity, and valency, influenced the electrolyte reactivity. The Na<inf>3</inf>PS<inf>3</inf>O<inf>1</inf> oxygen analogue was found to have superior chemical stability against the sodium metal electrode, paving the way towards high-performance, long lifetime and reliable rechargeable solid-state sodium batteries. © 2023 The Authors. ChemSusChem published by Wiley-VCH GmbH.

### RE020
- ZoteroKey: B2G4YI9G
- 相关性等级: A
- 发表年份: 2023
- 作者: Bekaert, L.; Akatsuka, S.; Tanibata, N.; de Proft, F.; Hubin, A.; Mamme, M.H.; Nakayama, M.
- 标题: Assessing the reactivity of the Na3PS4 solid-state electrolyte with the sodium metal negative electrode using total trajectory analysis with neural-network potential molecular dynamics
- 期刊: Journal of Physical Chemistry C
- DOI: 10.1021/acs.jpcc.3c02379
- 摘要: Rechargeable batteries play a central role in the global shift from fossil fuels to renewable energy. Since the commercial introduction of lithium-ion batteries in the early 1990s, recent progress is focused on the development of solid-state materials and new battery chemistries. Specifically, solid-state sodium ion batteries are an attractive alternative alongside lithium-based rechargeable batteries, with improvements in safety, lifespan, sustainability, and price. Critical to the battery performance are electrode-electrolyte interfaces since undesirable side-reactions often proceed between electrode and electrolyte materials. In addition, atomistic or electronic-level knowledge on the reactions at the interface is limited due to technical difficulties of experimental observation. Computational studies on interfacial reactivity, such as first-principles techniques, have also long been limited by computational limitations. Recent advances using neural-network potential molecular dynamics simulations are allowing significantly larger systems and longer timescales to be simulated at a significantly reduced computational cost without loss of accuracy. In this study, the chemical stability of the glass-ceramic Na<inf>3</inf>PS<inf>4</inf> solid-state electrolyte with the sodium metal electrode is investigated through a combined total trajectory analysis computational and experimental approach. PS<inf>4</inf> groups in the Na<inf>3</inf>PS<inf>4</inf> material were found to decompose sequentially into PS<inf>3</inf>, PS<inf>2</inf>, PS, and phosphide and sulfide species through the insertion of sodium atoms. Whereas the decomposition is thermodynamically favored, it is kinetically hindered due to steric effects in the PS<inf>3</inf> intermediate. Machine learning-assisted analysis was found to be able to visualize the reactivity tendencies of individual element types. The formed SEI layer exhibited a good chemical stability and a low electronic conductivity. These findings provide new design principles to optimize and develop new solid-state electrolytes with an increased chemical stability toward the sodium metal electrode. © 2023 The Authors. Published by American Chemical Society.

### RE021
- ZoteroKey: E79NDDIZ
- 相关性等级: B
- 发表年份: 2024
- 作者: Bin Jassar, M.; Michel, C.; Abada, S.; De Bruin, T.; Tant, S.; Nieto-Draghi, C.; Steinmann, S.N.
- 标题: A perspective on the molecular modeling of electrolyte decomposition reactions for solid electrolyte interphase growth in lithium-ion batteries
- 期刊: Advanced Functional Materials
- DOI: 10.1002/adfm.202313188
- 摘要: The solid electrolyte interphase (SEI) is a thin heterogeneous layer formed at the anode/electrolyte interface in lithium-ion batteries as a consequence of the reduction of the electrolyte. The initial formation of the SEI inhibits the direct contact between the electrode and the electrolyte and thus protects the battery. However, the composition, structure, and size of the SEI evolve over time and the growth of the SEI is considered the primary mechanism leading to the gradual deterioration of the battery performance. Despite the importance of the SEI and its growth, the atomistic understanding of the underlying elementary reaction steps remains partial. Molecular modeling of the electrolyte decomposition is key to gain detailed insights that are complementary to experiments for the reactions occurring in this heterogenous interphase. In this perspective, the electron transport mechanisms are first described from the anode to the electrolyte through the SEI and highlight the importance of the inorganic/organic interface within the heterogeneous SEI: it is where the electrolyte decomposition reactions are likely to occur. Finally, a view is provided on the current progress on molecular modeling techniques (e.g., Density Functional Theory, force fields, machine learning potentials) of the SEI and the challenges each method faces. © 2024 The Authors. Advanced Functional Materials published by Wiley-VCH GmbH.

### RE022
- ZoteroKey: 2L2VZWHB
- 相关性等级: B
- 发表年份: 2025
- 作者: Borshon, I.Z.; Jabbari, V.; Kingston, T.A.; Shahbazian-Yassar, R.; Yurkiv, V.
- 标题: Deep learning analysis of solid-electrolyte interphase microstructures in lithium-ion batteries
- 期刊: Advanced Materials Interfaces
- DOI: 10.1002/admi.202500558
- 摘要: A comprehensive understanding of the solid-electrolyte interphase (SEI) in lithium-ion batteries is crucial for improving energy efficiency, battery performance, and safety. In this study, a transformer-based instance segmentation framework, integrating deep convolutional neural networks is introduced with a feature pyramid network (FPN), to quantitatively analyze High-Resolution Transmission Electron Microscopy (HRTEM) images and explain the complex microstructural features of the SEI. The model is trained on a dataset of simulated HRTEM images generated using Density Functional Theory (DFT)-optimized grain boundary (GB) structures and calibrated with experimental microscope parameters. The model achieves robust segmentation performance, with training and validation mean intersection over union (mIOU) values of 0.98 and 0.96, respectively. On unseen test data, the model attains mean area match (AM) scores of 91.4% for GBs, 92.3% for Li<inf>2</inf>CO<inf>3</inf>, 91.7% for LiF, 88.7% for LiOH, and 88.6% for Li<inf>2</inf>O. These quantitative results highlight the model's high fidelity and its ability to capture subtle variations in crystallographic orientations and material contrasts. By enabling detailed, statistically grounded segmentation of SEI components, the approach offers valuable insights into ion transport and degradation mechanisms, paving the way for more resilient and efficient energy storage solutions. © 2025 The Author(s). Advanced Materials Interfaces published by Wiley-VCH GmbH.

### RE023
- ZoteroKey: KXWML2DC
- 相关性等级: A
- 发表年份: 2024
- 作者: Cao, C.; Carbone, M.R.; Komurcuoglu, C.; Shekhawat, J.S.; Sun, K.; Guo, H.; Liu, S.; Chen, K.; Bak, S.-M.; Du, Y.; Weiland, C.; Tong, X.; Steingart, D.A.; Yoo, S.; Artrith, N.; Urban, A.; Lu, D.; Wang, F.
- 标题: Atomic insights into the oxidative degradation mechanisms of sulfide solid electrolytes
- 期刊: Cell Reports Physical Science
- DOI: 10.1016/j.xcrp.2024.101909
- 摘要: Electrochemical degradation of solid electrolytes is a major roadblock in the development of solid-state batteries. Combining X-ray absorption spectroscopy characterization, first-principles simulations, and machine learning, here we report the atomic-scale oxidative degradation mechanisms of sulfide electrolytes using Li<inf>3</inf>PS<inf>4</inf> (LPS) as a model system. The degradation begins with a decrease of Li neighbor affinity to S atoms, followed by the formation of S-S bonds as the PS<inf>4</inf> tetrahedron deforms. After the first cycle, the PS<inf>4</inf> motifs become strongly distorted, and PS<inf>3</inf> motifs start to form. The distortion of PS<inf>4</inf> and the formation of S-S bonds are correlated with an increased interfacial impedance. We identify the spectral fingerprints of the local structural evolution and use them as a proxy for the electrochemical stability of phosphorus sulfide electrolytes, as demonstrated in argyrodite Li<inf>6</inf>PS<inf>5</inf>Cl. This study provides guidance for controlling macroscopic reactions through microstructural engineering and can advance the rational design of sulfide electrolytes. © 2024 The Authors

### RE024
- ZoteroKey: EBETTLW8
- 相关性等级: A
- 发表年份: 2024
- 作者: Chaney, G.; Golov, A.; van Roekeghem, A.; Carrasco, J.; Mingo, N.
- 标题: Two-step growth mechanism of the solid electrolyte interphase in argyrodyte/Li-metal contacts
- 期刊: ACS Applied Materials & Interfaces
- DOI: 10.1021/acsami.4c02548
- 摘要: The structure and growth of the solid electrolyte interphase (SEI) region between an electrolyte and an electrode is one of the most fundamental yet less well-understood phenomena in solid-state batteries. We present an atomistic simulation of the SEI growth for one of the currently promising solid electrolytes (Li<inf>6</inf>PS<inf>5</inf>Cl), based on ab initio-trained machine learning interatomic potentials, for over 30,000 atoms during 10 ns, well beyond the capabilities of conventional molecular dynamics. This unveils a two-step growth mechanism: a Li-argyrodite chemical reaction leading to the formation of an amorphous phase, followed by a kinetically slower crystallization of the reaction products into a 5Li<inf>2</inf>S·Li<inf>3</inf>P·LiCl solid solution. The simulation results support the recent, experimentally founded hypothesis of an indirect pathway of electrolyte reduction. These findings shed light on the intricate processes governing SEI evolution, providing a valuable foundation for the design and optimization of next-generation solid-state batteries. © 2024 American Chemical Society.

### RE025
- ZoteroKey: G3YA6245
- 相关性等级: D
- 发表年份: 2019
- 作者: Chang, Z.; Xinjun, C.
- 标题: The impact of environmental factors on stock-recruitment relationship of spotted mackerel-based on bayesian model averaging method
- 期刊: Haiyang Xuebao
- DOI: 10.3969/j.issn.0253-4193.2019.02.009
- 摘要: Spotted mackerel (Scomber australasicus) is an important pelagic and economic species in northwest Pacific. The life cycle is relatively short, and the stock resources is obviously affected by the recruitment. It is important to know the recruitment of spotted mackerel for the stock resources and sustainable utilization. The data include 6 factors which are sea surface temperature of first spawning ground (SST1), sea surface temperature of second spawning ground(SST2), sea surface temperature of feeding ground (SST3), tidal range (TR), Pacific decadal oscillation(PDO) and spawning stock biomass(SSB), all factors and recruitment are used to build the forecasting model. The Bayesian model averaging (BMA) not only give us the importance of the factors in explaining the recruitment, but also can predict the recruitment. The result shows the spawning stock biomass is most important factor for recruitment with long and stable explanatory ability, the second is SST3, which may be due to the fact that supplemental groups lived longer in the feeding grounds and the temperature of the feeding grounds had a greater impact on the growth and survival of larvae or eggs. Meanwhile, PDO, TR, SST2 and SST1 are also important for recruitment models. The forecast, based on BMA which takes the advantages of each model into consideration, is better than single models, and can be used for the recruitment prediction of spotted mackerel. © 2019, Editorial Office of Haiyang Xuebao. All rights reserved.

### RE026
- ZoteroKey: FWX5CDGY
- 相关性等级: B
- 发表年份: 2022
- 作者: Chen, B.-R.; Walker, C.M.; Kim, S.; Kunz, M.R.; Tanim, T.R.; Dufek, E.J.
- 标题: Battery aging mode identification across NMC compositions and designs using machine learning
- 期刊: Joule
- DOI: 10.1016/j.joule.2022.10.016
- 摘要: A comprehensive understanding of lithium-ion battery (LiB) lifespan is the key to designing durable batteries and optimizing use protocols. Although battery lifetime prediction methods are flourishing, diagnosis of the root causes of aging and degradation have not yet been well developed nor studied for a broad mixture of designs and use cases. Here, we create a machine-learning (ML)-based framework that distinguishes aging modes using multiple electrochemical signatures recorded cycle-by-cycle. The predominant aging behaviors include a combination of loss of active materials in cathode (LAM<inf>PE</inf>) and a loss of Li inventory (LLI) in Li plating or solid electrolyte interphase (SEI) formation, manifested from 44 batteries representing two cathode chemistries, two electrode loadings, and five charging rates. The aging mode classification accuracy is 86% using features within the first 50 cycles and increases to 88% beyond 225 cycles. The same features can quantify the percentage of end-of-life LAM<inf>PE</inf> with only 4.3% of error. © 2022 Elsevier Inc.

### RE027
- ZoteroKey: RDFUM8YR
- 相关性等级: D
- 发表年份: 2025
- 作者: Chen, Y.; Jiang, J.
- 标题: UAV visual localization via integrated steerable semantic feature learning and density-based clustering
- 期刊: IEEE Transactions on Circuits and Systems for Video Technology
- DOI: 10.1109/TCSVT.2025.3539383
- 摘要: Unmanned aerial vehicles (UAVs) visual localization capabilities provide a promising solution for ensuring reliable navigation, especially in environments where Global Navigation Satellite System (GNSS) signals are obstructed or unavailable. It can be implemented without reliance on external signals or additional equipments. However, significant changes in the appearance of the ground surface, as well as variations in illumination, rotation, and viewpoint, make the matching between UAV imagery and reference satellite images challenging. In this study, a UAV visual localization method based on deep learning features with steerable semantic information and density-based clustering is proposed to enhance the robustness and accuracy of localization. The proposed lightweight semantic-aware steerable feature extraction network (SemSNet) integrates a multilevel reduced semantic segmentation block (MR-SSB) to extract local features with rotation-invariant semantic and structural information. MR-SSB learns pixel-level semantic features domain adaptively by leveraging semantic information from an off-the-shelf semantic segmentation network combined with a semantic label remapping technique. During the matching phase, a hybrid density-based clustering integrating multiple Gaussian models (MGMDBC) identifies corresponding reference regions to maximize covisibility. Experiments conducted on public and self-collected challenging UAV datasets demonstrate that our method can effectively overcome severe changes in viewpoint and ground surface. Our method achieves a minimal average localization error of under 5 m and a maximum improvement of 6.38 m in accuracy compared to previous models. © 1991-2012 IEEE.

### RE028
- ZoteroKey: HKKI3BLA
- 相关性等级: A
- 发表年份: 2021
- 作者: Choi, E.; Jo, J.; Kim, W.; Min, K.
- 标题: Searching for mechanically superior solid-state electrolytes in Li-ion batteries via data-driven approaches
- 期刊: ACS Applied Materials & Interfaces
- DOI: 10.1021/acsami.1c07999
- 摘要: Li-ion solid-state electrolytes (SSEs) have great potential, but their commercialization is limited due to interfacial contact stability issues and the formation and growth of dendrites. In this study, a machine learning regression algorithm was implemented to screen for mechanically superior SSEs among 17,619 candidates. Elasticity information (14,238 structures) was imported from an available database, and their machine learning descriptors were constructed using physiochemical and structural properties. A surrogate model for predicting the shear and bulk moduli exhibited R2 values of 0.819 and 0.863, respectively. The constructed model was applied to predict the elastic properties of potential SSEs, and first-principles calculations were conducted for validation. Furthermore, the application of an active learning process, which reduced the prediction uncertainty, was clearly demonstrated to improve the R2 score from approximately 0.6-0.8 by adding only 32-63% of new data sets depending on the type of modulus. We believe that the current model and additional data sets can accelerate the process of finding optimal SSEs to satisfy the mechanical conditions being sought. © 2021 American Chemical Society.

### RE029
- ZoteroKey: ZWGRQJFX
- 相关性等级: D
- 发表年份: 2022
- 作者: Choi, H.-S.; Lee, Y.-J.; Park, H.; Cho, W.-J.
- 标题: Biocompatible potato-starch electrolyte-based coplanar gate-type artificial synaptic transistors on paper substrates
- 期刊: International journal of molecular sciences
- DOI: 10.3390/ijms232415901
- 摘要: In this study, we propose the use of artificial synaptic transistors with coplanar-gate structures fabricated on paper substrates comprising biocompatible and low-cost potato-starch electrolyte and indium–gallium–zinc oxide (IGZO) channels. The electrical double layer (EDL) gating effect of potato-starch electrolytes enabled the emulation of biological synaptic plasticity. Frequency dependence measurements of capacitance using a metal-insulator-metal capacitor configuration showed a 1.27 μF/cm2 at a frequency of 10 Hz. Therefore, strong capacitive coupling was confirmed within the potato-starch electrolyte/IGZO channel interface owing to EDL formation because of internal proton migration. An electrical characteristics evaluation of the potato-starch EDL transistors through transfer and output curve resulted in counterclockwise hysteresis caused by proton migration in the electrolyte; the hysteresis window linearly increased with maximum gate voltage. A synaptic functionality evaluation with single-spike excitatory post-synaptic current (EPSC), paired-pulse facilitation (PPF), and multi-spike EPSC resulted in mimicking short-term synaptic plasticity and signal transmission in the biological neural network. Further, channel conductance modulation by repetitive presynaptic stimuli, comprising potentiation and depression pulses, enabled stable modulation of synaptic weights, thereby validating the long-term plasticity. Finally, recognition simulations on the Modified National Institute of Standards and Technology (MNIST) handwritten digit database yielded a 92% recognition rate, thereby demonstrating the applicability of the proposed synaptic device to the neuromorphic system. © 2022 by the authors.

### RE030
- ZoteroKey: TSCLU3TX
- 相关性等级: B
- 发表年份: 2023
- 作者: Chun, G.H.; Gong, S.H.; Kim, H.-S.; Shim, J.H.; Yu, S.
- 标题: Enhancing the interfacial stability of all-solid-state high-energy sodium-ion batteries by coating materials: first principles calculations
- 期刊: Applied Surface Science
- DOI: 10.1016/j.apsusc.2023.156479
- 摘要: All-solid-state batteries are promising next-generation batteries owing to their enhanced safety and high energy density. Recently, all-solid-state sodium-ion batteries have broadly investigated owing to low price and abundance of sodium. Various types of solid electrolytes (SEs) exhibiting high ionic conductivities have been investigated for all-solid-state Na-ion batteries. However, a few studies have been reported for the interfacial stability of sodium SEs against high-energy cathode materials. In this study, we systematically investigated the interfacial stability between ten sodium superionic conductors and 16 high-energy oxide cathode materials. The calculation results indicated that sodium sulfide and selenide SEs generally exhibit chemical incompatibility with cathode materials, suggesting that interfacial coating should be employed to alleviate the interfacial reaction. We utilized high-throughput screening process to identify promising coating materials between sodium SEs and cathode materials. Eight compounds from 7,398Na-containing compounds were screened as promising coating materials, which considerably reduced the chemical reactivity at the interface. The findings of this study can provide design strategies for the all-solid-state sodium-ion batteries. © 2023

### RE031
- ZoteroKey: GDISASXA
- 相关性等级: B
- 发表年份: 2022
- 作者: Chun, G.H.; Shim, J.H.; Yu, S.
- 标题: Computational investigation of the interfacial stability of lithium chloride solid electrolytes in all-solid-state lithium batteries
- 期刊: ACS Applied Materials & Interfaces
- DOI: 10.1021/acsami.1c22104
- 摘要: All-solid-state Li-ion batteries (ASSLIBs) with solid electrolytes (SEs) are promising next-generation batteries owing to their high energy density and high safety. Recently, lithium chloride SEs have attracted increasing attention because of their high ionic conductivity and broad electrochemical stability window. However, only a few studies have been reported for the application of lithium chloride SEs in high-energy ASSLIBs employing lithium metal anodes and high-voltage cathode materials. This study examines the interfacial stability of lithium chloride SEs toward lithium metal anodes and high-voltage cathode materials using first-principles calculations. Calculation results indicate the chemical instability of lithium chloride SEs toward lithium metal anodes. Metallic phases are formed by reduction reactions resulting in the continuous decomposition of lithium chloride SEs. In addition, lithium chloride SEs exhibit high reactivity toward high-voltage cathode materials, resulting in interfacial resistance by decomposition reactions. Computational screening is performed to explore coating materials to stabilize the interfaces, demonstrating that binary halides are appropriate for the anode and 54 compounds are discovered for the cathode. Among the coating materials for the cathode, several ternary oxides such as LiAl5O8, Li2MoO4, and LiTaO3 are found to be promising for enhancing the interfacial stability between lithium chloride SEs and high-voltage cathode materials. © 2021 American Chemical Society.

### RE032
- ZoteroKey: 5TUTLV7J
- 相关性等级: A
- 发表年份: 2021
- 作者: Cipollone, D.; Yang, H.; Yang, F.; Bright, J.; Liu, B.; Winch, N.; Wu, N.; Sierros, K.A.
- 标题: 3D printing of an anode scaffold for lithium batteries guided by mixture design-based sequential learning
- 期刊: Journal of Materials Processing Technology
- DOI: 10.1016/j.jmatprotec.2021.117159
- 摘要: The application of safe, high energy-density solid-state lithium (Li) metal batteries is hindered by dendrite growth, poor interfacial contact, and side reactions between the Li metal and the solid-state ceramic electrolyte. The use of a three-dimensional (3D) porous copper (Cu) scaffold has shown to be an effective solution to enabling a Li metal anode. However, it is difficult to fabricate such 3D structures rapidly and controllably. Herein, a 3D printing approach has been developed to fabricate a 3D anode structure with controlled dimension, geometry, and chemical composition. In addition, mixture design-based sequential learning is used to guide design and optimization of the printing ink formula as well as the rheological and operating parameters of the 3D printing process. Inks are patterned directly onto the NASICON-type Li<inf>1+x</inf>Al<inf>x</inf>3+M<inf>2−x</inf>4+(PO<inf>4</inf>)<inf>3</inf> (LATP) electrolyte, yielding scaffolds with a range of pore sizes. The printed scaffolds and the electrode-electrolyte interface are characterized using symmetric cell cycling, X-ray photoelectron spectroscopy, and scanning electron microscopy. The characterization results show that the 3D printed structure benefits both interfacial stability and the suppression of lithium dendrite growth. The Li|Cu@LATP@Cu|Li symmetrical cell with a 3D printed Cu scaffold exhibits a polarization voltage of 60 mV at a current density of 0.05 mA/cm2. This work shows that machine learning based on experimental design and statistical analysis leads to reduced experimental effort in optimizing the 3D printing process. © 2021 Elsevier B.V.

### RE033
- ZoteroKey: I9FDILQY
- 相关性等级: C
- 发表年份: 2021
- 作者: Crawford, A.J.; Choi, D.; Balducci, P.J.; Subramanian, V.R.; Viswanathan, V.V.
- 标题: Lithium-ion battery physics and statistics-based state of health model
- 期刊: Journal of Power Sources
- DOI: 10.1016/j.jpowsour.2021.230032
- 摘要: A pseudo-2d model using COMSOL Multiphysics® software simulates performance degradation of Li-ion batteries when subjected to peak shaving grid service. Multiple degradation pathways are considered, including solid electrolyte interphase (SEI) formation and breakdown, cathode dissolution and its effect on SEI formation. The model is validated by simulating commercial cell performance. We develop a global model simulating performance across all chemistries, along with a model treating chemistries individually. There is good agreement between these two models for various optimization parameters such as SEI equilibrium potential, cathode dissolution exchange current density, solvent diffusivity in the SEI and SEI ionic conductivity. To circumvent time constraints related to the COMSOL model, a 0d global model is developed, which fits data well. Good agreement for various optimization parameters is obtained among the COMSOL global & individual chemistry models and the 0-d model. A top-down, statistics-based model using current, voltage, and anode expansion rate as degradation predictors is developed using insights from the physics-based model. This model predicts degradation for multiple grid services and electric vehicle drive cycles with high accuracy and provides the pathway to develop an efficient battery management system combining machine learning and findings from computationally intensive physics-based algorithms. © 2021

### RE034
- ZoteroKey: A84S2DUP
- 相关性等级: D
- 发表年份: 2025
- 作者: Cui, T.; Zhang, L.; Yan, H.; Cao, Y.; Li, R.; Yang, Z.; Wang, J.-Q.; Xiao, G.
- 标题: Transient thermomechanical response of an electrolyte supported planar solid oxide electrolysis cell under dynamic loading conditions
- 期刊: Energy and AI
- DOI: 10.1016/j.egyai.2025.100590
- 摘要: Solid oxide electrolysis cells (SOECs) offer high efficiency, noble-metal-free construction, and broad power adaptability, making them promising for large-scale green hydrogen production integrated with renewable energy. However, the intermittency of renewable energy induces spatial and temporal gradients in temperature and electrochemical fields of the cell, leading to stress concentrations and potential mechanical failure. Understanding the transient thermomechanical response during dynamic loading of a SOEC is thus crucial for evaluating the electrochemical performance and predicting cell lifetime. While previous studies focused on developing steady-state models to investigate the thermal stress in the cell, we develop a transient multi-physics model to capture the coupled thermo–electro–chemo–mechanical behavior of an electrolyte-supported planar SOEC under dynamic operating conditions. Numerical simulations are performed with varying power control strategies, heating rates and water vapor molar fractions. Results reveal that the electrolyte layer consistently experiences the highest average maximum principal stress and failure risk. Stepped current density control induces a higher heating rate and thermal stress compared to stepped voltage control. Additionally, a slower water molar fraction decline reduces electrochemical reaction and heat absorption rates, leading to a slower temperature rise and reduced thermal stress. To enable rapid and accurate prediction of critical thermomechanical responses, a Random Forest Regression model is trained on simulation data using gas inlet heating rate as input. The model accurately predicts temperature and stress in the electrolyte layer and demonstrates strong generalization on unseen scenarios. The integration of high-fidelity physics-based modeling and machine learning provides a foundation for intelligent SOEC control and real-time optimization, enhancing system reliability and extending operational lifetime under renewable energy operation. © 2025

### RE035
- ZoteroKey: 33P9LK5F
- 相关性等级: D
- 发表年份: 2026
- 作者: Dai, J.; Ji, C.; Du, H.; Liu, C.; Zhai, C.; Sun, W.; Liu, Y.
- 标题: Multi-scale modeling framework for lithium-ion battery performance evaluation and electrode structure optimization
- 期刊: Journal of Energy Storage
- DOI: 10.1016/j.est.2025.119567
- 摘要: Lithium-ion batteries have been considered as a significant component in the modern energy structure. The capacity retention during long-term operation and the charging efficiency under fast charging conditions need to be improved for the further development of lithium-ion batteries. These macroscopic performances are strongly correlated to the mesoscopic electrode morphology and the microscopic reactions on the electrode particle surfaces. However, the complex interaction among the factors in different scale has not been adequately explored in previous studies. In this work, a multi-scale battery model is constructed to investigate the impact mechanisms of solid electrolyte interface (SEI) growth, lithium deposition, and electrode morphology on the long-term operational performance of lithium-ion batteries. Furthermore, an electrode structure optimization framework is established by combining Bayesian optimization method with the multi-scale model. The electrode porosity and particle size are optimized simultaneously to achieve a better comprehensive performance. Specifically, the performance in terms of charging efficiency, storage capacity, and capacity retention rate are improved by 56 %, 13 % and 82 % respectively compared with the initial mean level. This framework is a promising one for investigating the effect of electrode microstructure on battery performance and optimizing the electrode structure to design high-performance batteries. © 2025 Elsevier Ltd

### RE036
- ZoteroKey: DVX5D23Z
- 相关性等级: B
- 发表年份: 2024
- 作者: das Goswami, B.R.; Abdisobbouhi, Y.; Du, H.; Mashayek, F.; Kingston, T.A.; Yurkiv, V.
- 标题: Advancing battery safety: integrating multiphysics and machine learning for thermal runaway prediction in lithium-ion battery module
- 期刊: Journal of Power Sources
- DOI: 10.1016/j.jpowsour.2024.235015
- 摘要: The safety concerns associated with lithium-ion batteries (LIBs) have led to the development of a novel framework combining advanced machine learning (ML) techniques with multiphysics modeling. Herein, we report an ML framework aiming to predict the occurrence of thermal runaway (TR) in the LIB module by employing a multiphysics model that incorporates thermal, electrochemical, and degradation sub-models. The focus of this research lies in understanding the degradation phenomenon associated with the breakdown of the solid electrolyte interface (SEI) on the negative electrode, which can trigger TR. The developed multiphysics model enables the investigation of electrochemical and degradation processes within batteries under various conditions, including constant charge/discharge and driving cycles. To capture the spatio-temporal temperature change, a graph neural network (GNN) for spatial change is coupled with a Long Short-Term Memory (LSTM) network for temporal evolution to form an integrated framework. The results demonstrate the high accuracy of the ML model in predicting battery temperatures in a module based on spatial and temporal temperature data obtained from temperature sensors attached to the batteries, hence, offering a means to detect TR before it occurs by identifying potential thermal hotspots. © 2024 Elsevier B.V.

### RE037
- ZoteroKey: B3K9Y6HU
- 相关性等级: C
- 发表年份: 2024
- 作者: Datta, J.; Koratkar, N.; Datta, D.
- 标题: Unlocking the potential of open-tunnel oxides: DFT-guided design and machine learning-enhanced discovery for next-generation industry-scale battery technologies
- 期刊: Energy Advances
- DOI: 10.1039/d4ya00014e
- 摘要: Lithium-ion batteries (LIBs) are ubiquitous in everyday applications. However, lithium (Li) is a limited resource on the planet and, therefore, not sustainable. As an alternative to lithium, earth-abundant and cheaper multivalent metals such as aluminum (Al) and calcium (Ca) have been actively researched in battery systems. However, finding suitable intercalation hosts for multivalent-ion batteries is urgently needed. Open-tunneled oxides represent a specific category of microparticles distinguished by the presence of integrated one-dimensional channels or nanopores. This work focuses on two promising open-tunnel oxides: niobium tungsten oxide (NTO) and molybdenum vanadium oxide (MoVO). The MoVO structure can accommodate a larger number of multivalent ions than NTO due to its larger surface area and different shapes. Specifically, the MoVO structure can adsorb Ca, Li, and Al ions with adsorption potentials ranging from around 4 to 5 eV. However, the adsorption potential for hexagonal channels of Al ions drops to 1.73 eV due to the limited channel area. The NTO structure exhibits an insertion/adsorption potential of 4.4 eV, 3.4 eV, and 0.9 eV for one Li, Ca, and Al, respectively. Generally, Ca ions are more readily adsorbed than Al ions in both MoVO and NTO structures. Bader charge analysis and charge density plots reveal the role of charge transfer and ion size in the insertion of multivalent ions such as Ca and Al into MoVO and NTO systems. Exploring open-tunnel oxide materials for battery applications is hindered by vast compositional possibilities. The execution of experimental trials and quantum-based simulations is not viable for addressing the challenge of locating a specific item within a large and complex set of possibilities. Therefore, it is imperative to conduct structural stability testing to identify viable combinations with sufficient pore topologies. Data mining and machine learning techniques are employed to discover innovative transition metal oxide materials. This study compares two machine learning algorithms, one utilizing descriptors and the other employing graphs to predict the synthesizability of new materials inside a laboratory setting. The outcomes of this study offer valuable insights into the exploration of alternative naturally occurring multiscale particles that exhibit promising potential for the utilization of multivalent ions in battery-related contexts. © 2024 RSC.

### RE038
- ZoteroKey: JLPYKL3K
- 相关性等级: D
- 发表年份: 2014
- 作者: Dendouga, A.; Oussalah, S.; Thienpont, D.; Lounis, A.
- 标题: Program for the optimization of an OTA for front end electronics based on multi objective genetic algorithms
- 期刊: 
- DOI: 10.1109/MIEL.2014.6842186
- 摘要: The design of an interface to a specific sensor induces costs and design time mainly related to the analog part. So to reduce these costs it should have been standardized like digital electronics. The aim of the present work is the elaboration of a method based on multi objectives genetic algorithms (MOGAS) to allow automated synthesis of analog and mixed systems. This proposed methodology is used to find the optimal dimensional transistor parameters (length and width) in order to obtain operational amplifier performances for analog and mixed CMOS (complementary metal oxide semi-conductor)-based circuit applications. Six performances are considered in this study, DC gain, unity-gain bandwidth, phase margin, power consumption, area, and slew rate. We used the Matlab optimization toolbox to implement the program. Also by using variables obtained from genetic algorithms, the operational transconductance amplifier (OTA) is simulated by using Cadence Virtuoso Spectre circuit simulator in standard TSMC RF 0.18μm CMOS technology. A good agreement is observed between the program optimization and electric simulation. © 2014 IEEE.

### RE039
- ZoteroKey: 9UP4VBDX
- 相关性等级: A
- 发表年份: 2023
- 作者: Deng, B.; Zhong, P.; Jun, K.; Riebesell, J.; Han, K.; Bartel, C.J.; Ceder, G.
- 标题: CHGNet as a pretrained universal neural network potential for charge-informed atomistic modelling
- 期刊: Nature Machine Intelligence
- DOI: 10.1038/s42256-023-00716-3
- 摘要: Large-scale simulations with complex electron interactions remain one of the greatest challenges for atomistic modelling. Although classical force fields often fail to describe the coupling between electronic states and ionic rearrangements, the more accurate ab initio molecular dynamics suffers from computational complexity that prevents long-time and large-scale simulations, which are essential to study technologically relevant phenomena. Here we present the Crystal Hamiltonian Graph Neural Network (CHGNet), a graph neural network-based machine-learning interatomic potential (MLIP) that models the universal potential energy surface. CHGNet is pretrained on the energies, forces, stresses and magnetic moments from the Materials Project Trajectory Dataset, which consists of over 10 years of density functional theory calculations of more than 1.5 million inorganic structures. The explicit inclusion of magnetic moments enables CHGNet to learn and accurately represent the orbital occupancy of electrons, enhancing its capability to describe both atomic and electronic degrees of freedom. We demonstrate several applications of CHGNet in solid-state materials, including charge-informed molecular dynamics in Li<inf>x</inf>MnO<inf>2</inf>, the finite temperature phase diagram for Li<inf>x</inf>FePO<inf>4</inf> and Li diffusion in garnet conductors. We highlight the significance of charge information for capturing appropriate chemistry and provide insights into ionic systems with additional electronic degrees of freedom that cannot be observed by previous MLIPs. © 2023, This is a U.S. Government work and not under copyright protection in the US; foreign copyright protection may apply.

### RE040
- ZoteroKey: 6MQQ8WX3
- 相关性等级: C
- 发表年份: 2025
- 作者: Deng, W.; Le, H.; Nguyen, K.T.P.; Gogu, C.; Medjaher, K.; Morio, J.; Wu, D.
- 标题: A generic physics-informed machine learning framework for battery remaining useful life prediction using small early-stage lifecycle data
- 期刊: Applied Energy
- DOI: 10.1016/j.apenergy.2025.125314
- 摘要: Predicting the remaining useful life (RUL) of fast-charging lithium-ion batteries using early-stage lifecycle data is remains challenging due to limited run-to-failure data and lack of knowledge on battery degradation mechanisms. To address this issue, a generic Physics-Informed Machine Learning (PIML) framework is developed. The PIML framework consists of two parallel branches: a physics-informed (PI) branch and a data-driven branch. The PI branch is a neural network stacked by the linear projection layers with embedded physics knowledge, while the data-driven branch is a task-specific machine-learning model. In addition, a three-step training strategy is introduced, including (1) Training the data-driven branch, (2) Training the PI branch for aligning physical consistency without updating the hyperparameters in the data-driven branch, and (3) Fine-tuning both branches simultaneously to achieve optimal performance. To validate this framework, a physics-based model that represents the growth of solid electrolyte interphase (SEI) and a dilated convolutional neural network are implemented in the PI and data-driven branches, respectively. The solid electrolyte interphase-informed dilated convolutional neural network (SEI-DCN) model is demonstrated on the Stanford–MIT–Toyota-battery dataset. Using only four lifecycle data, the SEI-DCN model achieves very high prediction accuracy compared to standard dilated CNNs and other state-of-the-art models under various testing conditions and lifetime ranges. Moreover, the framework is generalizable to different physics-based battery degradation models. © 2025

### RE041
- ZoteroKey: B2CWCHTQ
- 相关性等级: B
- 发表年份: 2020
- 作者: Deringer, V.L.
- 标题: Modelling and understanding battery materials with machine-learning-driven atomistic simulations
- 期刊: JPhys Energy
- DOI: 10.1088/2515-7655/abb011
- 摘要: The realistic computer modelling of battery materials is an important research goal, with open questions ranging from atomic-scale structure and dynamics to macroscopic phenomena. Quantum-mechanical methods offer high accuracy and predictive power in small-scale atomistic simulations, but they quickly reach their limits when complex electrochemical systems are to be studied-for example, when structural disorder or even fully amorphous phases are present, or when reactions take place at the interface between electrodes and electrolytes. In this Perspective, it is argued that emerging machine learning based interatomic potentials are promising tools for studying battery materials on the atomistic and nanometre length scales, affording quantum-mechanical accuracy yet being many orders of magnitude faster, and thereby extending the capabilities of current battery modelling methodology. Initial applications to solid-state electrolyte and anode materials in lithium-ion batteries are highlighted, and future directions and possible synergies with experiments are discussed. © 2020 The Author(s). Published by IOP Publishing Ltd

### RE042
- ZoteroKey: 6DRF7YUX
- 相关性等级: D
- 发表年份: 2023
- 作者: Ding, D.; Yang, L.; Yu, H.; He, Y.; Li, J.
- 标题: Characterization of the sulfur corrosion of paper-wrapped windings in the terahertz range
- 期刊: IEEE Transactions on Dielectrics and Electrical Insulation
- DOI: 10.1109/TDEI.2022.3226137
- 摘要: Dibenzyl disulfide (DBDS) in mineral insulating oil reacts with the copper wires of windings in the oil-immersed power equipment, thereby decreasing oil-paper insulation properties and even transformer faults. Existing methods applied to detect sulfur corrosion depend mainly on visual observation, which is destructive to the windings. A laboratory study on the characterization of sulfur corrosion in paper-wrapped windings based on reflection terahertz (THz) time-domain spectrum (TDS) is introduced. Test results demonstrate that copper sulfide (Cu2S), a typical corrosion product, shows a significant absorption and scattering in the THz range. Neither the thickness nor the status of insulating paper nor the oxides on the surface of copper conductor greatly influence corrosion detection. The 2-D image of the corrosion morphology of the winding is obtained by X - Y horizontal scanning, and the corrosion degree (CD) of the winding is characterized based on reflection THz-TDS. © 1994-2012 IEEE.

### RE043
- ZoteroKey: CIKZ35BH
- 相关性等级: D
- 发表年份: 2023
- 作者: Ding, Y.
- 标题: Automatic modulation recognition of communication signal based on wavelet transform combined with singular value and NCA-CNN
- 期刊: 
- DOI: 10.1109/WOCC58016.2023.10139354
- 摘要: In communication signal recognition, there are problems such as a tedious feature extraction process and low applicability of extracted features. This paper simulates wireless communication channels and suggests an algorithm that uses nearest neighbor component analysis (NCA) along with convolutional neural networks (CNN) for classification. The algorithm chooses wavelet entropy (WE), wavelet approximate energy ratio (WAER), and the first 2-4 singular values as the core features. Eight different forms of modulations, including GFSK, CPFSK, B-FM, DSB-AM, SSB-AM, BPSK, QPSK and PAM4 would be automatically classified using the technique. According to the experiment results, the average recognition accuracy for the eight signals is 93.6% when the signal-to-noise ratio is 30dB. In addition, this paper also discusses the results and accuracy of the model to identify 6 and 10 types of signal modulation and studies the accuracy of the recognition under different signal-to-noise ratios, verifying the robustness of the model. © 2023 IEEE.

### RE044
- ZoteroKey: WBBRRYP4
- 相关性等级: D
- 发表年份: 2025
- 作者: Dong, M.; Luo, Y.; Lei, W.; Ren, M.; Guo, A.
- 标题: State difference identification method of parallel battery module based on electrochemical impedance spectroscopy
- 期刊: Diangong Jishu Xuebao/Transactions of China Electrotechnical Society
- DOI: 10.19595/j.cnki.1000-6753.tces.241821
- 摘要: Single lithium is used in the form of a battery module in various series and parallel systems after consistency screening to meet high-voltage and significant capacity application demands of power or energy storage systems. Still, during the working process, the battery's solid electrolyte interface (SEI) continuously forms and thickens, contributing to the battery's aging. The existing battery management technology is challenging to identify the module charging and discharging promptly, which can cause thermal runaway accidents, undoubtedly endangering the safe and stable operation of large-scale energy storage. This paper employs a state difference identification method for the parallel battery module based on electrochemical impedance spectroscopy technology. Firstly, this paper aims to design a 0% to 18% state of health difference in the parallel battery modules. The electrochemical impedance spectroscopy of the battery modules is tested. The impedance characteristics of the parallel battery modules are analyzed under various states of charge and state of health. Secondly, Randles' equivalent circuit models are built. Model parameters are fitted based on EIS test results, and relaxation time analysis confirms the accuracy of the model parameters. The suitable equivalent circuit parameters are extracted. Further, Spearman's correlation analysis examines the correlation between the parameters and SOC and SOH. The parameters of strong correlation with SOH and weak correlation with SOC are identified, determining the characteristic parameters for distinguishing the state differences of the parallel battery module. Finally, a support vector machine training model is developed to distinguish between battery states. Measuring experiments were conducted using an electrochemical impedance spectroscopy testing system and a battery charging and discharging cycle system. The batteries were placed in a thermostat to ensure constant temperature conditions. An 18650 ternary lithium-ion battery was selected due to its high energy density and endurance. The samples were pretreated to achieve the best overall performance, using a 0.5C constant current and constant voltage to charge and a 0.2C constant current to discharge five times. The samples were placed in the thermostat for 5 minutes to stabilize the temperature. Then, the samples were measured, and data were collected from 100%SOC to 10%SOC. The conclusions of this study are as follows. (1) The difference in the module can make the real impedance of the EIS in the 0.01～1 Hz band and the imaginary impedance in the 1～100 Hz band show a significant difference. (2) The simulation effect of the Randles equivalent circuit is good, in which R<inf>s</inf>, R<inf>p1</inf>, R<inf>p2</inf>, and the guide Y<inf>1</inf> have high correlation with SOH, which can be used as feature parameters. (3) The support vector machine identification model can effectively identify the state difference of the parallel battery module, and the accuracy reaches 94.12%. The EIS test of the battery module can reflect the state of the internal single battery. This paper develops a battery equivalent circuit model, calculates and determines the characteristic parameters, and constructs an identification model, providing a theoretical basis and technical route for detecting battery states in large-scale battery modules after work extension. © 2025 China Machine Press. All rights reserved.

### RE045
- ZoteroKey: JB6EEDHF
- 相关性等级: A
- 发表年份: 2024
- 作者: Dou, Z.; Duan, H.; Lin, Y.; Xia, Y.; Zheng, M.; Xu, Z.
- 标题: High-throughput screening lithium alloy phases and investigation of ion transport for solid electrolyte interphase layer
- 期刊: Wuli Huaxue Xuebao/ Acta Physico - Chimica Sinica
- DOI: 10.3866/PKU.WHXB202305039
- 摘要: Solid electrolyte interphase (SEI) layers derived from the side reactions between Li metal anode and electrolyte, have great impacts on the electrochemical performance of lithium batteries. In solid-state batteries, SEI layers are also required as the electrical insulators but an ionic conductors, and the mechanical reinforcements for withstanding volume change and suppressing dendritic growth in Li metal anode. Introducing LiF substrates into SEI layers can significantly reduce the electron tunneling ability from Li anode to SEI layer, meanwhile providing the excellent interfacial mechanical strength. However, LiF has a very high energy barrier for ion diffusion, hindering the rapid lithium ion diffusion from SEI layer to lithium anode. Therefore, it is necessary to introduce lithium alloy phases with higher ionic conductivity into the LiF matrix to provide sufficient ion diffusion channels. By the data mining technology, high-throughput first-principle calculation and ab-initio molecular dynamics simulations, this work performed phase diagram and ion diffusion energy barrier calculations to evaluate the thermodynamic stabilities and lithium diffusion abilities of several lithium alloys. 27 lithium alloys that can be used as Li-ion conducting phases in the LiF-based artificial SEI layers are screened. Meanwhile, the structure-function relationship analysis of lithium alloys uncovers that the crystal structure type of lithium alloys has more significant impacts on lithium ion diffusion than alloy elements, that is, lithium alloy __ structures with the space group of I43d and Fm3__m have very excellent lithium ion transport performance, while the diffusion __ channels of lithium alloy structures with the space group of Pm3m and F43__m are narrow, leading to the poor lithium ion transport performance. In addition, this work uncovers a physical image of lithium ion transport in artificial SEI interface, that is, lithium ion diffusion in LiF crystal bulk is quite difficult, while the diffusion resistance at LiF grain boundaries and LiF/LiM alloy interfaces is small. © Editorial office of Acta Physico-Chimica Sinica.

### RE046
- ZoteroKey: 9ZDY9QMA
- 相关性等级: D
- 发表年份: 2022
- 作者: Du, M.; Zhang, J.; Wang, G.; Liu, C.; Wang, Z.
- 标题: Response of bacterial community composition and co-occurrence network to straw and straw biochar incorporation
- 期刊: Frontiers in Microbiology
- DOI: 10.3389/fmicb.2022.999399
- 摘要: Microbial decomposition plays a crucial role in the incorporation of straw and straw biochar (SSB) into soil. Lime concretion black soil (LCBS) is a typical low-medium crop yield soil, and it is also one of the main soil types for grain production in China. However, the link between SSB additions and soil bacterial communities in LCBS remains unclear. This study explored the effects of SSB incorporation on bacterial community composition, structure and co-occurrence network patterns at different soil depths and maize growth stages. The results showed that soil PH, soil organic matter and total nitrogen significantly affected the seasonality and stratification of the soil bacterial community. The composition and diversity of bacterial communities were significantly affected by growth period and treatment rather than soil depth. Specifically, the bacterial community diversity increased significantly with crop growth at 0–20 cm, decreased the relative abundance of Actinobacteria, and increased the relative abundance of Proteobacteria and Acidobacteria. SF (straw with fertilizer) and BF (straw biochar with fertilizer) treatments decreased bacterial community diversity. Co-occurrence networks are more complex in BF, S (straw), and SF treatments, and the number of edge network patterns is increased by 92.5, 40, and 60% at the maturity stage compared with F (fertilizer) treatment, respectively. Moreover, the positive effect of straw biochar on the bacterial network pattern increased with time, while the effect of straw weakened. Notably, we found that rare species inside keystone taxa (Gemmatimonadetes and Nitrospirae) play an indispensable role in maintaining bacterial network construction in LCBS. This study offers a comprehensive understanding of the response of soil bacterial communities to SSB addition in LCBS areas, and provides a reference for further improvement of LCBS productivity. © © 2022 Du, Zhang, Wang, Liu and Wang.

### RE047
- ZoteroKey: N4AFQYT2
- 相关性等级: B
- 发表年份: 2023
- 作者: Ebmeyer, W.; Dholabhai, P.P.
- 标题: High-throughput prediction of oxygen vacancy defect migration near misfit dislocations in SrTiO3/BaZrO3 heterostructures
- 期刊: Materials Advances
- DOI: 10.1039/d3ma00850a
- 摘要: Among their numerous technological applications, semi-coherent oxide heterostructures have emerged as promising candidates for applications in intermediate temperature solid oxide fuel cell electrolytes, wherein interfaces influence ionic transport. Since misfit dislocations impact ionic transport in these materials, oxygen vacancy formation and migration at misfit dislocations in oxide heterostructures are central to their performance as an ionic conductor. Herein, we report high-throughput atomistic simulations to predict thousands of activation energy barriers for oxygen vacancy migration at misfit dislocations in SrTiO<inf>3</inf>/BaZrO<inf>3</inf> heterostructures. Dopants display a noticeable effect as higher activation energies are uncovered in their vicinity. Interface layer chemistry has a fundamental influence on the magnitude of activation energy barriers since they are dissimilar at misfit dislocations as compared to coherent terraces. Lower activation energies are uncovered when oxygen vacancies migrate toward misfit dislocations, but higher energies when they hop away, revealing that oxygen vacancies would get trapped at misfit dislocations and impact ionic transport. The results herein offer atomic scale insights into ionic transport at misfit dislocations and fundamental factors governing the ionic conductivity of thin film oxide electrolytes. © 2024 RSC

### RE048
- ZoteroKey: GCZ2FNK2
- 相关性等级: A
- 发表年份: 2023
- 作者: Eckhardt, J.K.; Kremer, S.; Fuchs, T.; Minnmann, P.; Schubert, J.; Burkhardt, S.; Elm, M.T.; Klar, P.J.; Heiliger, C.; Janek, J.
- 标题: Influence of microstructure on the material properties of LLZO ceramics derived by impedance spectroscopy and brick layer model analysis
- 期刊: ACS Applied Materials & Interfaces
- DOI: 10.1021/acsami.3c10060
- 摘要: Variants of garnet-type Li<inf>7</inf>La<inf>3</inf>Zr<inf>2</inf>O<inf>12</inf> are being intensively studied as separator materials in solid-state battery research. The material-specific transport properties, such as bulk and grain boundary conductivity, are of prime interest and are mostly investigated by impedance spectroscopy. Data evaluation is usually based on the one-dimensional (1D) brick layer model, which assumes a homogeneous microstructure of identical grains. Real samples show microstructural inhomogeneities in grain size and porosity due to the complex behavior of grain growth in garnets that is very sensitive to the sintering protocol. However, the true microstructure is often omitted in impedance data analysis, hindering the interlaboratory reproducibility and comparability of results reported in the literature. Here, we use a combinatorial approach of structural analysis and three-dimensional (3D) transport modeling to explore the effects of microstructure on the derived material-specific properties of garnet-type ceramics. For this purpose, Al-doped Li<inf>7</inf>La<inf>3</inf>Zr<inf>2</inf>O<inf>12</inf> pellets with different microstructures are fabricated and electrochemically characterized. A machine learning-assisted image segmentation approach is used for statistical analysis and quantification of the microstructural changes during sintering. A detailed analysis of transport through statistically modeled twin microstructures demonstrates that the transport parameters derived from a 1D brick layer model approach show uncertainties up to 150%, only due to variations in grain size. These uncertainties can be even larger in the presence of porosity. This study helps to better understand the role of the microstructure of polycrystalline electroceramics and its influence on experimental results. © 2023 The Authors. Published by American Chemical Society.

### RE049
- ZoteroKey: B8ASMBYX
- 相关性等级: D
- 发表年份: 2004
- 作者: Ehn, M.; Nourizad, N.; Bergström, K.; Ahmadian, A.; Nyrén, P.; Lundeberg, J.; Hober, S.
- 标题: Toward pyrosequencing on surface-attached genetic material by use of DNA-binding luciferase fusion proteins
- 期刊: Analytical Biochemistry
- DOI: 10.1016/j.ab.2004.02.005
- 摘要: Mutation detection and single-nucleotide polymorphism genotyping require screening of large samples of materials and therefore the importance of high-throughput DNA analysis techniques is significant. Pyrosequencing is a four-enzyme bioluminometric DNA sequencing technology based on the sequencing-by-synthesis principle. Currently, the technique is limited to simultaneous analysis of 96 or 384 samples. Earlier, attempts to increase the sample capacity were made using micromachined filter chamber arrays where parallel analyses of nanoliter samples could be monitored in real time. We have developed a strategy for specific immobilization of the light-producing enzyme luciferase to the DNA template within a reaction chamber. By this approach, luciferase is genetically fused to a DNA-binding protein (Klenow polymerase or Escherichia coli single-stranded DNA-binding (SSB) protein) and to a purification handle (Z<inf>basic</inf>). The proteins are produced in E. coli and purified using cation and anion exchange chromatography with removal of Z<inf>basic</inf>. The produced proteins have been analyzed using an assay for complete primer extension of DNA templates immobilized on magnetic beads detected by pyrosequencing chemistry. Results from these experiments show that the proteins bind selectively to the immobilized DNA and that their enzymatic domains were active. Z<inf>basic</inf>-SSB-luciferase produced the highest signal in this assay and was further exploited as enzymatic reagent for DNA sequencing. © 2004 Elsevier Inc. All rights reserved.

### RE050
- ZoteroKey: CPSUE5ST
- 相关性等级: D
- 发表年份: 2023
- 作者: Esmaeilpour, M.; Jana, S.; Li, H.; Soleymanibrojeni, M.; Wenzel, W.
- 标题: A solution-mediated pathway for the growth of the solid electrolyte interphase in lithium-ion batteries
- 期刊: Advanced Energy Materials
- DOI: 10.1002/aenm.202203966
- 摘要: Lithium-ion batteries (LIBs) are a widely used battery technology. During the initial LIB cycle, a passivation layer, called the solid electrolyte interphase (SEI), forms on the anode surface, which plays a crucial role in the performance and long-term cyclability of LIBs. The overall mesoscale mechanisms of SEI formation and its composition remain elusive both in experimental and computational approaches. Here a multiscale approach to comprehensively characterize the growth and composition of the SEI based on a chemistry-specific reaction network is presented. Generating an ensemble of over 50 000 simulations representing different reaction conditions, it is found that the organic SEI forms and grows in a solution-mediated pathway by aggregation of SEI precursors far away from the surface via a nucleation process. The subsequent rapid growth of these nuclei leads to the formation of a porous layer that eventually covers the surface. This finding offers a solution to the paradoxical situation that SEI constituents can form only near the surface, where electrons are available, but does not stop growing when this narrow region is covered. The study is able to identify the key reaction parameters that determine SEI thickness, which pave the way to optimize battery performance and lifetime. © 2023 The Authors. Advanced Energy Materials published by Wiley-VCH GmbH.
