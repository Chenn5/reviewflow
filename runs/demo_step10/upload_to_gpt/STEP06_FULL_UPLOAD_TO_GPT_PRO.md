# ReviewFlow Step 06：GPT Pro 单次上传文献智能分类任务包

## 0. 你必须先读的任务声明

你正在执行 AI 综述写作项目中的 **Step 06 / section_classification / 文献智能分类**。

**任务ID：STEP06_FULL_20260422_131433**  
**预期论文总数：274**  
**预期结果文件名：STEP06_FULL_RESULT.csv**

本文件已经包含本任务所需的全部材料：论文题目、完整大纲、允许章节号、全部论文清单。你不需要读取用户本地路径，也不要要求用户再上传其他文件。

重要边界：

- 你负责：根据标题、摘要和相关性等级，判断每篇文献的最直接相关章节、间接相关章节、核心贡献与应用点。
- 你不负责：写入 Zotero、生成 Zotero 标签、改动本地文件。
- 不要联网补充论文事实，不要基于你记忆中的论文内容扩写；分类判断以本文件中的标题和摘要为主。
- 对摘要信息不足或跨章节争议较大的文献，应降低置信度，而不是臆测。

## 1. 用户操作方式

用户希望只上传一次、下载一次。请你完成全部 274 篇文献后，生成一个可下载 CSV 文件，文件名必须为：

```text
STEP06_FULL_RESULT.csv
```

如果当前界面无法创建下载文件，则退而求其次：只输出一个完整 CSV 代码块，不要输出任何解释文字。

## 2. 综述题目

Rationalizing and Designing Interfaces in All-Solid-State Batteries via a Data-Driven Multiscale Framework

## 3. 可用章节号，只能从以下章节中选择

- 2.1: 固态电解质的高通量筛选
- 2.2: 界面保护层与复合材料的智能设计
- 3.1: 离子传输动力学与空间电荷效应
- 3.2: 界面反应演化与化学稳定性
- 3.3: 机械失效机制与枝晶生长调控
- 4.1: 先进界面表征与结构分析
- 4.2: 性能预测与制造工艺优化

## 4. 完整大纲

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






## 5. 输出 CSV 格式，必须完全一致

CSV 表头必须逐字等于：

```csv
任务ID,总序号,编号,ZoteroKey,Zotero快速定位标识,最直接相关章节,间接相关章节,核心贡献与应用点,置信度,分类理由
```

每一列的含义：

- 任务ID：每一行都填 `STEP06_FULL_20260422_131433`。
- 总序号：照抄论文清单中的总序号。
- 编号：照抄 RE 编号，例如 RE001。
- ZoteroKey：逐字照抄输入，不得修改、不得为空替换。
- Zotero快速定位标识：格式为“标题前2个英文词 + 第一作者姓氏 + 年份”；如果标题或作者缺失，基于已有信息生成。
- 最直接相关章节：只能填一个 x.x 章节号；如果 D 级或无关，填“无”。
- 间接相关章节：可填“无”、一个 x.x 章节号，或多个章节号；多个用中文分号“；”分隔。
- 核心贡献与应用点：一句话说明该论文如何用于最直接相关章节写作；无关文献写“无直接应用”。
- 置信度：0-1 小数，例如 0.92、0.71、0.55。
- 分类理由：简洁说明标题/摘要中的哪些线索支持该分类。

## 6. 分类规则

1. 必须输出全部 274 行，不得遗漏，不得合并。
2. 行顺序必须与下方论文清单完全一致。
3. 编号、总序号、ZoteroKey 必须逐字照抄输入。
4. 判断依据主要是标题和摘要，不要臆测摘要没有的信息。
5. 最直接相关章节必须精确到 x.x 子章节，且只能从“可用章节号”中选择。
6. 间接相关章节可以用于跨章节材料；没有则填“无”。
7. 相关性等级为 D 或明显无关的文献，最直接相关章节和间接相关章节都填“无”。
8. 低置信度不等于无关。若文献可能相关但摘要不足，保留最可能章节并给 0.50-0.65 的置信度。
9. 不要输出 Markdown 表格；不要输出解释；不要在 CSV 前后添加说明文字。
10. 若生成下载文件，请在最终回复中只提供下载链接和一句“已生成 STEP06_FULL_RESULT.csv”。

## 7. 输出前强制自检

在生成最终 CSV 文件前，请自行检查：

- 行数是否正好为 274 行，不含表头。
- 每一行任务ID是否都是 `STEP06_FULL_20260422_131433`。
- 总序号是否从 1 到 274，且没有缺失。
- RE 编号是否与论文清单完全一致。
- ZoteroKey 是否逐字照抄，没有被改写、截断或移动。
- 最直接相关章节和间接相关章节是否只使用允许章节号或“无”。
- D 级或明显无关文献是否填“无”。
- CSV 表头是否完全一致。

## 8. 全部论文清单

### 总序号 1 / 274｜RE001
- ZoteroKey: ES9GC7GQ
- 相关性等级: C
- 发表年份: 2024
- 作者: Adenusi, H.; Passerini, S.
- 标题: Lithium batteries – lithium secondary batteries – Li-ion battery | ionic liquid electrolytes
- 期刊: 
- DOI: 
- 摘要: Lithium-ion battery technology poses safety issues due to the inherent incompatibility and flammability of the organic solvent-based liquid electrolytes. Ionic liquids have emerged as ideal materials that can supersede such solvents due to their unique physicochemical properties and propensity for rational design; they are integral for the development of lithium-ion batteries with superior safety, lifetime and performance. In this chapter, we present the recent advances of ionic liquid electrolytes for lithium-ion batteries outlining their functional structure, physicochemical properties and use case for post-lithium batteries. Lastly, we provide an outlook for the optimization of ionic liquid-based electrolytes utilizing computational models, machine learning methods and advanced operando experiments. © 2025 Elsevier Inc. All rights are reserved, including those for text and data mining, AI training, and similar technologies.

### 总序号 2 / 274｜RE002
- ZoteroKey: SS5IX6RM
- 相关性等级: D
- 发表年份: 2019
- 作者: Afshari, E.; Amirabadi, M.
- 标题: Single-stage multiport capacitive-link universal power converter as a solid-state transformer for nanogrid and microgrid applications
- 期刊: 
- DOI: 10.1109/APEC.2019.8722056
- 摘要: This paper presents a single-stage capacitive-ac-link multiport power converter, which can function as an interface for interconnection of different types of sources and loads, dc or ac, in multi-input/multi-output systems and solid-state transformer (SST) applications. The proposed single-stage converter topology can actively manage the power flow between the sources and loads. This converter transfers the energy through a small high frequency capacitive-ac-link, which eliminates the need for electrolytic capacitors. If galvanic isolation is required a compact high frequency transformer can be added to the link. In this paper, a multiport system with a three-phase ac input source, one three-phase ac load, one photovoltaic (PV) source, and one battery energy storage system is considered to investigate and study different power flow scenarios in the proposed converter. The simulation and experimental results verify the promising features of the proposed single-stage topology as a multiport converter. © 2019 IEEE.

### 总序号 3 / 274｜RE003
- ZoteroKey: 3P2QNBXF
- 相关性等级: D
- 发表年份: 2025
- 作者: Ali, M.; Svaluto-Moreolo, M.S.; Nadal, L.; Vílchez, F.J.; Fábrega, J.M.
- 标题: Performance improvement of directly modulated VCSEL-based BVT via optical SSB filter and time-delay neural network
- 期刊: 
- DOI: 10.1109/ICMLCN64995.2025.11140060
- 摘要: In the rapidly evolving landscape of optical fiber communication, achieving high performances in short to long reach transmission systems is paramount. Particularly, for addressing the challenges posed by future networks, bandwidth/bi-trate variable transceiver (BVT) based on directly modulated (DM) vertical cavity surface-emitting lasers (VCSELs) represents an attractive and efficient solution. This paper presents an approach that combines optical single sideband (SSB) filtering at the transmitter and time delay neural network (TDNN) at the receiver to enhance the performance of VCSEL-based BVT. We investigated the effects of DM VCSELs' chirp characteristics on signal integrity. By using its ability to represent complex time-varying signals, the proposed TDNN successfully compensates for the inherent chirp in DM VCSELs, improving signal quality and lowering bit error rates (BERs). Using an optical SSB filter simultaneously reduces the effects of chromatic dispersion. Our results demonstrate that the combination of a 20 GHz bandwidth SSB filter and a trained TDNN model with a correlation coefficient of 0.9875 provides capacities in the 80-53 Gb/s range, at the BER of 4.62•10-3, for short-to-medium-reach transmission networks with fiber lengths up to 40 km. © 2025 IEEE.

### 总序号 4 / 274｜RE004
- ZoteroKey: BYDEG2NR
- 相关性等级: D
- 发表年份: 2024
- 作者: Almazrouei, M.; Park, S.; Houck, M.; De Volder, M.; Hochgreb, S.; Boies, A.
- 标题: Synthesis pathway of layered-oxide cathode materials for lithium-ion batteries by spray pyrolysis
- 期刊: ACS Applied Materials & Interfaces
- DOI: 10.1021/acsami.4c06503
- 摘要: We report the synthesis of LiCoO<inf>2</inf> (LCO) cathode materials for lithium-ion batteries via aerosol spray pyrolysis, focusing on the effect of synthesis temperatures from 600 to 1000 °C on the materials’ structural and morphological features. Utilizing both nitrate and acetate metal precursors, we conducted a comprehensive analysis of material properties through X-ray diffraction (XRD), Raman spectroscopy, thermogravimetric analysis (TGA), and scanning electron microscopy (SEM). Our findings reveal enhanced crystallinity and significant oxide decomposition within the examined temperature range. Morphologically, nitrate-derived particles exhibited hollow, spherical shapes, whereas acetate-derived particles were irregular. Guided by high-temperature X-ray diffraction (HT-XRD) data, the formation of a layered LCO oxide structure, with distinct spinel Li<inf>2</inf>Co<inf>2</inf>O<inf>4</inf> and layered oxide LCO phases was shown to emerge at different annealing temperatures. Optimally annealed particles showcased well-defined layered structures, translating to high electrochemical performance. Specifically, nitrate-based particles annealed at 775 °C for 1 h demonstrated initial discharge capacities close to 179 mAh/g, while acetate-based particles, annealed at 750 °C for 3 h, achieved 136 mAh/g at a 0.1C discharge rate. This study elucidates the influence of synthesis conditions on LCO cathode material properties, offering insights that advance high throughput processes for lithium-ion battery materials synthesis. © 2024 The Authors. Published by American Chemical Society.

### 总序号 5 / 274｜RE005
- ZoteroKey: C6U47KFS
- 相关性等级: D
- 发表年份: 2023
- 作者: Amit, K.; Assam, A.; Raj, A.
- 标题: Pressure-flow characteristics of a microchannel combining super-hydrophobicity and wall compliance
- 期刊: Microfluidics and Nanofluidics
- DOI: 10.1007/s10404-023-02672-1
- 摘要: Drag is a major concern in microfluidic devices impacting flow stability, energy efficiency, and fluid flow control. Minimizing drag enhances performance and efficiency in various applications, such as flow stabilization microdevices, microvalves, and micropumps. Often, superhydrophobicity is utilized for drag-reduction applications. However, superhydrophobic surfaces tend to fail at higher Reynolds numbers. This paper investigates the pressure-flow characteristics of a microchannel having a superhydrophobic bottom wall with embedded air-cavities, and a deformable top membrane, both numerically and theoretically. The aim is to understand fluid flows in the deformable superhydrophobic microchannel and leverage its water-repellent property and deformability both together to reduce drag while maintaining the durability of the superhydrophobic wall. Two-way fluid–structure interaction (FSI) and unsteady volume of fluid (VOF) methods are employed for fluid–solid boundary and liquid–air interface at ridge-cavity, respectively. A novel theoretical model has been developed for the pressure-flow characteristics of a microchannel with a deformable top and superhydrophobic bottom wall. The theoretical and numerical results for pressure drop across the microchannel have shown a good agreement with a maximum deviation of 6.69%. Four distinct types of microchannels viz, smooth (S) (rigid non-textured), smooth with deformable top (SDT), smooth with superhydrophobic bottom (SSB), and smooth with superhydrophobic bottom and deformable top wall (SSBDT) have been investigated for the comparison of their pressure-flow characteristics. The Poiseuille Number (fRe) for SSBDT microchannel is found to be lowest with an average of 18.7% and a maximum of 23.5% lower than S microchannel at Re = 60. Up to 48.59% of reduction in pressure drop was observed for the SSBDT microchannel as compared to smooth (S) microchannel of the same dimensions. Furthermore, critical Reynolds Number (Re<inf>critical</inf>) (at which the air–water interface breaks and super-hydrophobicity vanishes) was found to be ~ 20% higher for the SSBDT microchannel compared to the SSB microchannel. Thus, the wall compliance in the SSBDT microchannel is found to increase the capability to sustain the super-hydrophobicity at higher Re numbers. The proposed approach for drag reduction in microchannel can be vital to enhance the efficiency and capability of numerous microdevices needing high Reynolds number flows, such as high throughput cell sorters, microvalves, and micropumps. © 2023, The Author(s), under exclusive licence to Springer-Verlag GmbH Germany, part of Springer Nature.

### 总序号 6 / 274｜RE006
- ZoteroKey: 24KE6WAP
- 相关性等级: A
- 发表年份: 2025
- 作者: An, Y.; Hu, T.; Pang, Q.; Xu, S.
- 标题: Observing Li nucleation at the Li metal-solid electrolyte interface in all-solid-state batteries
- 期刊: ACS Nano
- DOI: 10.1021/acsnano.5c00816
- 摘要: Benefiting from the significantly improved energy density and safety, all-solid-state lithium batteries (ASSLBs) are considered to be one of the most promising next-generation energy technologies. Their practical applications, however, are strongly impeded by Li dendrite formation. Despite this recognized challenge, a comprehensive understanding of the Li dendrite nucleation and formation mechanism remains elusive. In particular, the initial locations of Li dendrite formation are still ambiguous: do Li clusters form directly at the Li anode surface, inside the bulk solid electrolyte (SE), or within the solid-electrolyte interphase (SEI)? Here, based on the deep-potential molecular dynamics simulations combined with enhanced sampling techniques, we investigate the atomic-level mechanism of Li cluster nucleation and formation at the Li anode/SE interface. We observe that an isolated Li cluster initially forms inside the SEI between the Li<inf>6</inf>PS<inf>5</inf>Cl SE and the Li metal anode, located ∼1 nm away from the Li anode/SEI boundary. The local electronic structure of the spontaneously formed SEI is found to be a key factor enabling the Li cluster formation within the SEI, in which a significantly decreased band gap could facilitate electronic conduction through the SEI and reduce Li+ ions to metallic Li atoms therein. Our work provides atomic-level insights into Li-dendrite nucleation at anode/SE interfaces in ASSLBs and could guide future design for developing Li-dendrite-inhibiting strategies. © 2025 American Chemical Society.

### 总序号 7 / 274｜RE007
- ZoteroKey: UWV2FW79
- 相关性等级: B
- 发表年份: 2025
- 作者: An, Y.; Pang, Q.
- 标题: Corner-sharing PS4–BS4Modes facilitate fast ion conduction in lithium thioborophosphate iodide glassy solid electrolytes
- 期刊: Journal of Physical Chemistry Letters
- DOI: 10.1021/acs.jpclett.5c02267
- 摘要: The amorphous nature and absence of grain boundaries in glassy solid electrolytes (GSEs) make them highly attractive for applications in all-solid-state lithium batteries (ASSLBs), leading candidates for next-generation energy storage technologies. A recently developed lithium thioborophosphate iodide GSE, composed of 30Li<inf>2</inf>S-25B<inf>2</inf>S<inf>3</inf>-45LiI-5P<inf>2</inf>S<inf>5</inf>(LBPSI), has demonstrated excellent room-temperature ionic conductivity and low activation energy. Despite this exciting finding, the underlying mechanism behind this ultrafast ion transport remains ambiguous. Here, we accurately fine-tune the foundational MACE-MP-0 model and perform large-scale machine learning molecular dynamics simulations to investigate the structural and ion dynamics in LBPSI GSE. Our results reveal that B<inf>2</inf>S<inf>3</inf>glass formers primarily form multibridged B<inf>x</inf>S<inf>y</inf>long-chain networks that impede Li+conduction. In contrast, P<inf>2</inf>S<inf>5</inf>gives rise to monotetrahedral PS<inf>4</inf>3–and ditetrahedral P<inf>2</inf>S<inf>7</inf>4–, which engage in distinctive corner-sharing modes with BS<inf>4</inf>5–tetrahedra, effectively disrupting the B<inf>x</inf>S<inf>y</inf>chains and enhancing Li+mobility. Furthermore, the polyhedral anion rotations of PS<inf>4</inf>3–and BS<inf>4</inf>5–in the corner-sharing PS<inf>4</inf>–BS<inf>4</inf>motifs further promote fast Li+conduction. © 2025 American Chemical Society

### 总序号 8 / 274｜RE008
- ZoteroKey: IE4MI7BK
- 相关性等级: C
- 发表年份: 2022
- 作者: Anderson, E.; Jonderian, A.; Khaliullin, R.Z.; McCalla, E.
- 标题: Combinatorial study of the Li-La-Zr-O system
- 期刊: Solid State Ionics
- DOI: 10.1016/j.ssi.2022.116087
- 摘要: Lithium-stuffed garnets based on Li<inf>7</inf>La<inf>3</inf>Zr<inf>2</inf>O<inf>12</inf> (LLZO) have attracted a lot of attention as candidate electrolytes for all-solid lithium batteries. Doping studies have shown that substitutions will induce lithium vacancies and convert the structure from tetragonal to cubic and greatly increase ionic conductivity. However, the impacts of structure and composition have not been fully decoupled. Herein, we systematically study over 700 samples from the Li-La-Zr-O composition space to produce phase stabilities over the entire pseudoternary for the first time. The results obtained for samples made at 900 °C show that the pyrochlore phase La<inf>2</inf>Zr<inf>2</inf>O<inf>7</inf>, previously only known to exist at its formal composition in the Li-La-Zr-O system, is in fact part of a large lithium containing solid solution region extending well into the pseudoternary. Furthermore, the LLZO phase of highest interest is also a solid solution with the cubic phase representing a very small region on the lithium-deficient side of Li<inf>7</inf>La<inf>3</inf>Zr<inf>2</inf>O<inf>12</inf> such that it is nearly impossible to synthesize the cubic phase in the Li-La-Zr-O system without the presence of the detrimental pyrochlore phase. We also show that the cubic phase here has only marginally higher bulk conductivity than the tetragonal phase, indicating that the structural change to cubic, though necessary, is not sufficient to yield the large improvements in conductivity seen in doping studies in the literature. We also demonstrate that secondary phases can help improve the grain boundary conductivity, as we reported previously in perovskite La-Li-Ti-O materials. © 2022

### 总序号 9 / 274｜RE009
- ZoteroKey: D55XI6G5
- 相关性等级: B
- 发表年份: 2024
- 作者: Anderson, E.; Zolfaghar, E.; Jonderian, A.; Khaliullin, R.Z.; McCalla, E.
- 标题: Comprehensive dopant screening in Li7La3Zr2O12 garnet solid electrolyte
- 期刊: Advanced Energy Materials
- DOI: 10.1002/aenm.202304025
- 摘要: Promising Li<inf>7</inf>La<inf>3</inf>Zr<inf>2</inf>O<inf>12</inf> (LLZO) garnet electrolytes for solid Li batteries are highly sensitive to doping to modify performance. Herein, LLZO samples with 59 different elemental dopants are synthesized with substitutions on each of the 3 sites (177 total materials). Many potential dopants successfully integrate into the LLZO garnet crystal structure (either cubic or tetragonal), while doping on the optimum site predicted from either previous DFT calculations or the far cheaper bond valence calculations promotes the cubic phase. Room temperature ionic conductivities of up to 1.2 × 10−3 S cm−1 are achieved demonstrating the quality of materials made in high-throughput here, and 36 different dopants yield a >10x improvement in conductivity over undoped LLZO. This opens up dramatically the playground for new garnet materials. Other important metrics for electrolytes are also screened systematically. Electronic conductivity is generally suppressed with doping, though certain dopants need to be avoided as they enhance the risk of dendrite formation. The electrochemical stability window of the doped LLZO samples is also screened carefully and shows tunability with certain dopants improving the high voltage stability while others help at low voltage. The results will therefore serve to guide rational codoping studies to combine the benefits of various dopants. © 2024 The Authors. Advanced Energy Materials published by Wiley-VCH GmbH.

### 总序号 10 / 274｜RE010
- ZoteroKey: SKPPJQ46
- 相关性等级: D
- 发表年份: 2014
- 作者: Angmo, D.; Espinosa, N.; Krebs, F.
- 标题: Indium tin oxide-free polymer solar cells: toward commercial reality
- 期刊: Green energy and technology
- DOI: 
- 摘要: Polymer solar cell (PSC) is the latest of all photovoltaic technologies which currently lies at the brink of commercialization. The impetus for its rapid progress in the last decade has come from low-cost high throughput production possibility which in turn relies on the use of low-cost materials and vacuum-free manufacture. Indium tin oxide (ITO), the commonly used transparent conductor, imposes the majority of the cost of production of PSCs, limits flexibility, and is feared to create bottleneck in the dawning industry due to indium scarcity and the resulting large price fluctuations. As such, finding a low-cost replacement of ITO is widely identified to be very crucial for the commercial feasibility of PSCs. In this regard, a variety of nanomaterials have shown remarkable potential matching up to and sometimes even surpassing the properties of ITO. This chapter elaborates the recent developments in ITO replacement which include, but are not limited to, the use of nanomaterials such as metal nanogrids, metal nanowires, carbon nanotubes, and graphene. The use of polymers and metals as replacement to ITO are described as well. Finally, recent progress in large-scale experiments on ITO-free PSC modules is also presented. © Springer-Verlag London 2014.

### 总序号 11 / 274｜RE011
- ZoteroKey: G75Q7FXB
- 相关性等级: D
- 发表年份: 2025
- 作者: Asemian, G.; Amini, M.; Kantarci, B.; Erol-Kantarci, M.
- 标题: DT-DDNN: a physical layer security attack detector in 5G RF domain for CAVs
- 期刊: IEEE Transactions on Vehicular Technology
- DOI: 10.1109/TVT.2025.3601032
- 摘要: The Synchronization Signal Block (SSB) is a fundamental component of the 5G New Radio (NR) air interface, crucial for the initial access procedure of Connected and Automated Vehicles (CAVs), and serves several key purposes in the network's operation. However, due to the predictable nature of SSB transmission, including the Primary and Secondary Synchronization Signals (PSS and SSS), jamming attacks are critical threats. These attacks, which can be executed without requiring high power or complex equipment, pose substantial risks to the 5G network, particularly as a result of the unencrypted transmission of control signals. Leveraging RF domain knowledge, this work presents a novel deep learning-based technique for detecting jammers in CAV networks. Unlike the existing jamming detection algorithms that mostly rely on network parameters, we introduce a double-threshold deep learning jamming detector by focusing on the SSB. The detection method is focused on RF domain features and improves the robustness of the network without requiring integration with the pre-existing network infrastructure. By integrating a preprocessing block that extracts PSS correlation and energy per null resource elements (EPNRE) characteristics, our method distinguishes between normal and jammed received signals with high precision. Additionally, by incorporating of Discrete Wavelet Transform (DWT), the efficacy of training and detection are optimized. A double-threshold double Deep Neural Network (DT-DDNN) is also introduced to the architecture complemented by a deep cascade learning model to increase the sensitivity of the model to variations of signal-to-jamming noise ratio (SJNR). Results show that the proposed method achieves 96.4% detection rate in extra low jamming power, i.e., SJNR between 15 to 30 dB which outperforms the single threshold DNN design with 86.0% detection rate and unprocessed IQ sample DNN design with 83.2% detection rate. Ultimately, the performance of DT-DDNN is validated through the analysis of real 5G signals obtained from a practical testbed, demonstrating a strong alignment with the simulation results. © IEEE. 2025 IEEE.

### 总序号 12 / 274｜RE012
- ZoteroKey: JS8MHULR
- 相关性等级: A
- 发表年份: 2023
- 作者: Asheri, A.; Fathidoost, M.; Glavas, V.; Rezaei, S.; Xu, B.-X.
- 标题: Data-driven multiscale simulation of solid-state batteries via machine learning
- 期刊: Computational Materials Science
- DOI: 10.1016/j.commatsci.2023.112186
- 摘要: The battery cell performance is determined by electro-chemo-mechanical mechanisms on different length scales. Though there exist multi-field multiscale simulation frameworks, the high computation cost prevents their wide application. It is even more challenging when it comes to all-solid-state batteries where the influence of the interface damage and delamination between the solid electrolyte and cathode active material plays a critical role in cell performance and degradation. In this contribution, we propose a novel multiscale strategy based on large datasets and machine learning. Thereby a large dataset of simulations is obtained at the microscale for electrolyte-active material two-phase representative elements by employing a coupled chemo-mechanical model with varying materials and state variables. The data is then used to train a surrogate model based on a neural network. The surrogate model is capable of predicting the microscopic behavior with respect to the theories and thermodynamics law but much more efficient to access soon after it is trained sufficiently well. The surrogate model is then employed in the multi-field two-level framework to predict the cell performance, particularly the impact of interface damage on the capacity loss. By comparing it with the original multi-field two-level simulation results, the data-driven multiscale strategy is shown to be promising with high accuracy and efficiency, demonstrating the large potential of data-driven multiscale simulations for lithium-ion battery design. © 2023 Elsevier B.V.

### 总序号 13 / 274｜RE013
- ZoteroKey: M97CYBGU
- 相关性等级: B
- 发表年份: 2019
- 作者: Aykol, M.; Kim, S.; Hegde, V.I.; Kirklin, S.; Wolverton, C.
- 标题: Computational evaluation of new lithium-3 garnets for lithium-ion battery applications as anodes, cathodes, and solid-state electrolytes
- 期刊: Physical Review Materials
- DOI: 10.1103/PhysRevMaterials.3.025402
- 摘要: In this work, we explore a set of new garnet oxide structures that can be used as an anode, cathode or solid-electrolyte in lithium-ion batteries (LIBs) using high-throughput density functional theory. We tested around 180 combinations of elemental substitutions for the dodecahedral X sites and octahedral Y sites in the Li3X3Y2O12 type garnet structure and identified 19 stable (i.e., on the convex hull) and 11 nearly stable (i.e., within 50 meV/atom of the convex hull) Li3 garnets with respect to decomposition to other stable phases in the Open Quantum Materials Database in the respective four-dimensional Li-X-Y-O chemical spaces. Our high-throughput screening strategy allows us to elucidate rules for garnet stability in terms of the ionic radii of the constituent elements. We evaluated the electrochemical window of these new, stable/nearly stable Li3-garnet compounds and classify each for potential applications as an anode, cathode, or solid-state electrolyte to be used in LIBs. Finally, Li+ ion diffusivity is calculated for the representative Li3Nd3W2O12 model system. The results we present here are expected to serve as a guideline for designing new garnet oxides for Li-ion battery applications. © 2019 American Physical Society.

### 总序号 14 / 274｜RE014
- ZoteroKey: AKHTHKAU
- 相关性等级: B
- 发表年份: 2026
- 作者: Bai, H.; Wang, X.; Gan, Y.; Zhao, X.; Jin, H.; Wang, G.; Kang, G.; Chen, W.
- 标题: Evaluation of life-cycle state of health for solid-state lithium batteries using a hybrid LSTM model
- 期刊: International Journal of Fatigue
- DOI: 10.1016/j.ijfatigue.2025.109323
- 摘要: Accurate prediction of the state of health (SOH) for solid-state lithium batteries (SSLBs) is essential to ensure their reliability and efficient operation, particularly given the limited reports on evaluating SOH across the whole life cycle. To address this gap, this study employs deep-learning methods to evaluate the SOH and conduct the life cycle assessment of three types of SSLBs: polyethylene oxide (PEO)-based, lithium aluminum titanium phosphate (LATP)-based and gel electrolyte (GE)-based systems. A hybrid model is proposed, integrating ​​long short-term memory networks to capture principal degradation trends and ​variational mode decomposition​ to eliminate high-frequency noise within health indicators, thereby enhancing the model’s capability to characterize nonlinear features. To optimize hyperparameters, a Particle Swarm Enhanced Sparrow Search Algorithm is developed, which introduces a challenger population and refined optimization strategies to improve global search capabilities and accelerate convergence. It effectively handles complex scenarios including curve instabilities, accelerated fatigue failure and knee points (KPs), while maintaining R2 above 0.91 and constraining MSE below 0.6. Several conclusions can be finally summarized: The GE batteries exhibit complex failure behavior with significant late-stage instabilities, rendering their SOH prediction more challenging, while the PEO batteries display stable cycling performance and prolonged life; However, the PEO batteries’ late-stage prediction accuracy is notably affected by KPs. In contrast, the LATP system presents consistently “smooth” capacity curves; we also observe the microstructural short crack propagation induced by high current charge–discharge significantly accelerates capacity’s fading process. Finally, a Paris Law-like behavior is established based on the capacity-cyclic number relationship in terms of current for solid-state lithium batteries. © 2025 Elsevier Ltd.

### 总序号 15 / 274｜RE015
- ZoteroKey: 6YP7UDBE
- 相关性等级: B
- 发表年份: 2023
- 作者: Bansal, P.; Li, Y.
- 标题: Multiphysics-informed machine learning for mechanical-induced degradation of silicon anode
- 期刊: 
- DOI: 10.1115/IMECE2023-113404
- 摘要: Silicon (Si) anode based lithium-ion batteries (LIBs) are being developed and used in various portable electronic technologies because of their better life cycle performance and safety. These Si anode based LIBs also provide a better capacity due to the unique intercalating mechanisms of lithium (Li) into Si. However, due to this unique mechanism, volumetric changes upto 300% have been observed in these batteries that leads to the development of internal stresses in the Si anode which ultimately results in cracking and delamination in it. These two cracking and delamination failure modes along with the growth of the solid electrolyte interface (SEI) on the exposed surface of Si anode leads to loss in the overall capacity of the battery. The capacity degradation can be simulated using FE models but these models take a long time to run and are computationally expensive. Hence, in this study, we develop a physics-informed machine learning technique for the capacity degradation of the Si anode based LIBs. 3D finite element (FE) models are built to understand the volumetric stresses induced cracking and delamination along with the capacity loss due to the growth of the SEI layer. The outputs from these FE models are then used to train the Gaussian process regression (GPR) surrogate model which can be used for the design of LIBs towards application-oriented properties such as high energy storage, fast charging or optimal life time by quickly and accurately predicting the capacity degradation in the battery. © 2023 American Society of Mechanical Engineers (ASME). All rights reserved.

### 总序号 16 / 274｜RE016
- ZoteroKey: RWY9XWQJ
- 相关性等级: B
- 发表年份: 2023
- 作者: Bansal, P.; Li, Y.
- 标题: Multiphysics-informed machine learning for battery design and health monitoring
- 期刊: 
- DOI: 10.1115/DETC2023-117113
- 摘要: Current Lithium-ion battery (LIBs) designs are nearing the end of their performance capabilities. As the application and demand on these LIBs are growing continuously, there is also a need for continuous innovation both in the area of battery design and the area of battery state of health (SoH) monitoring. Using a silicon (Si) anode instead of a traditionally used graphite electrode allows an increase in the performance of existing LIBs. However, this increased performance comes at the cost of large stresses that develop in the anode as a result of large volumetric changes due to the unique alloying mechanism of the Lithium (Li) into the Si during the battery cycling. These volumetric stresses cause the development of cracks within the Si anode and delamination of the anode from the substrate, which leads to the capacity loss in the battery along with the growth of solidelectrolyte interface (SEI) on the exposed surfaces of the anode. In this study, we develop a physics-informed machine learning (PIML) model to monitor the SoH of the battery based on the output of these coupled failure modes of Si. 3D finite element (FE) models are built to explore how the large volumetric changes cause cracking and delamination in Si and how the SEI growth on the resultant exposed interfaces leads to the degradation of the battery. The outputs of these FE simulations will finally be used to train multiple Gaussian process regression (GPR) models, which combine together to estimate the SoH of the battery under the interactive effects of the studied failure modes. From the results of the study, it is evident that the developed PIML model which uses the output of LIB FE models, which include coupled failure modes, can be used to efficiently (using only 11.4% of charging time) estimate the SoH of the battery with reasonable accuracy (3.04% error). © 2023 American Society of Mechanical Engineers (ASME). All rights reserved.

### 总序号 17 / 274｜RE017
- ZoteroKey: GAXNZPEW
- 相关性等级: B
- 发表年份: 2017
- 作者: Baral, A.K.; Tsur, Y.
- 标题: Impedance spectroscopy of Gd-doped ceria analyzed by genetic programming (ISGP) method
- 期刊: Solid State Ionics
- DOI: 10.1016/j.ssi.2017.04.003
- 摘要: This work presents the distribution function of relaxation time (DFRT) analysis of Gd doped ceria (GDC) and cobalt co-doped GDC prepared by precipitation method. Ionic transport properties and grain-boundary phenomena are discussed thoroughly based on the DFRT. The impedance results, especially the bulk and grain-boundary conductivities (σ<inf>b</inf> and σ<inf>gb</inf>) and activation energies (E<inf>b</inf> and E<inf>gb</inf>) obtained from the ISGP, are compared with the values obtained from the Equivalent Circuit Model. Grain boundary space charge (SC) effects discussed so far in the literature, generally do not consider the defect interaction between the oxygen vacancies and acceptor dopants in ceria and other oxide ion conductors. However, ISGP study clearly evidence the co-existence of SC effect and defect association in grain boundary regions, and both contribute to the grain boundary resistance (R<inf>gb</inf>) at lower temperatures. The effect of sintering aid (Co) on the grain boundary activity is discussed considering both phenomena. Lower sintering temperature of the samples results in a relatively smaller grain boundary potential (Ф(0)) i.e., 0.15, 0.17 and 0.19V at 300°C in 0, 1 and 3mol% Co co-doped GDC, respectively. © 2017 Elsevier B.V.

### 总序号 18 / 274｜RE018
- ZoteroKey: 9UDCFK2E
- 相关性等级: B
- 发表年份: 2025
- 作者: Barman, S.; Sarkar, U.
- 标题: Screening of potential candidates for solid electrolyte interphase materials for lithium-ion batteries through a data-driven approach
- 期刊: Physical Chemistry Chemical Physics
- DOI: 10.1039/d5cp02726h
- 摘要: Material property prediction through machine learning has emerged as a revolutionary approach for diminishing hardships in the design of optimal materials for practical applications. Herein, we used a machine learning approach to refine over 11 664 solid electrolyte interphase materials and identified potential candidates in terms of chemical stability at the molecular level, solvation energy and ease of synthesis, thereby obtaining insights for discoveries of new effective optimal interphase materials for lithium-ion batteries. The predicted accuracy of chemical reactivity parameters and solvation energy was in the range of 86.7-91.3% by uncovering atomistic input features. Dipole moments, number of heteroatoms, NHOH count, heavy atom count, number of hydrogen acceptors and donors, several surface area descriptors (PEOE_VSA1, PEOE_VSA4, SMR_VSA6, SMR_VSA10, EState_VSA10, VSA_EState1, VSA_EState2), kappa index (kappa1), and functional groups (fr_ketone, fr_alkyl_halide, fr_nitro), etc. have been identified as key factors influencing solvation energy and chemical reactivity, offering critical guidance for screening the materials. These insights enable the strategic selection of SEI materials with chemical stabilities that effectively impact dendrite formation, thereby having the potential to enhance the performance and longevity of electrochemical systems. For the ideal identified candidates that have solid electrolyte interphase-affecting characteristics, the predicted property values perfectly align with the actual values. The predicted solvation energy, chemical hardness, and electrophilicity index are in the ranges of 1.433-5.677 kcal mol−1, 10.796-17.530, and 0.270-0.390, respectively, along with a low synthetic accessible score of 1.219-2.260. Non-ideal materials with the predicted solvation energy, chemical hardness, electrophilicity index and synthetic accessibility score are in the ranges of 85.354-300.982 kcal mol−1, 1.820-4.005, 2.030-4.823, and 4.002-7.422, respectively, demonstrating the model's robustness for reliable prediction, along with poor solid electrolyte interphase-suppressing characteristics. The most intriguing feature of our work is the molecules containing the elements fluorine, nitrogen and carbon, which define stable SEI candidates, while sulphur, oxygen, nitrogen, and carbon-containing molecules reduce the stable SEI formation capability. This result highlights a robust workflow that can guide the future discovery of materials through property optimization, particularly for dendrite suppression. © 2025 The Royal Society of Chemistry.

### 总序号 19 / 274｜RE019
- ZoteroKey: VYWT9RAH
- 相关性等级: A
- 发表年份: 2023
- 作者: Bekaert, L.; Akatsuka, S.; Tanibata, N.; de Proft, F.; Hubin, A.; Mamme, M.H.; Nakayama, M.
- 标题: Increasing the sodium metal electrode compatibility with the Na3PS4 solid-state electrolyte through heteroatom substitution
- 期刊: ChemSusChem
- DOI: 10.1002/cssc.202300676
- 摘要: Rechargeable batteries are essential to the global shift towards renewable energy sources and their storage. At present, improvements in their safety and sustainability are of great importance as part of global sustainable development goals. A major contender in this shift are rechargeable solid-state sodium batteries, as a low-cost, safe, and sustainable alternative to conventional lithium-ion batteries. Recently, solid-state electrolytes with a high ionic conductivity and low flammability have been developed. However, these still face challenges with the highly reactive sodium metal electrode. The study of these electrolyte-electrode interfaces is challenging from a computational and experimental point of view, but recent advances in molecular dynamics neural-network potentials are finally enabling access to these environments compared to more computationally expensive conventional ab-initio techniques. In this study, heteroatom-substituted Na<inf>3</inf>PS<inf>3</inf>X<inf>1</inf> analogues, where X is sulfur, oxygen, selenium, tellurium, nitrogen, chlorine, and fluorine, are investigated using total-trajectory analysis and neural-network molecular dynamics. It was found that inductive electron-withdrawing and electron-donating effects, alongside differences in heteroatom atomic radius, electronegativity, and valency, influenced the electrolyte reactivity. The Na<inf>3</inf>PS<inf>3</inf>O<inf>1</inf> oxygen analogue was found to have superior chemical stability against the sodium metal electrode, paving the way towards high-performance, long lifetime and reliable rechargeable solid-state sodium batteries. © 2023 The Authors. ChemSusChem published by Wiley-VCH GmbH.

### 总序号 20 / 274｜RE020
- ZoteroKey: B2G4YI9G
- 相关性等级: A
- 发表年份: 2023
- 作者: Bekaert, L.; Akatsuka, S.; Tanibata, N.; de Proft, F.; Hubin, A.; Mamme, M.H.; Nakayama, M.
- 标题: Assessing the reactivity of the Na3PS4 solid-state electrolyte with the sodium metal negative electrode using total trajectory analysis with neural-network potential molecular dynamics
- 期刊: Journal of Physical Chemistry C
- DOI: 10.1021/acs.jpcc.3c02379
- 摘要: Rechargeable batteries play a central role in the global shift from fossil fuels to renewable energy. Since the commercial introduction of lithium-ion batteries in the early 1990s, recent progress is focused on the development of solid-state materials and new battery chemistries. Specifically, solid-state sodium ion batteries are an attractive alternative alongside lithium-based rechargeable batteries, with improvements in safety, lifespan, sustainability, and price. Critical to the battery performance are electrode-electrolyte interfaces since undesirable side-reactions often proceed between electrode and electrolyte materials. In addition, atomistic or electronic-level knowledge on the reactions at the interface is limited due to technical difficulties of experimental observation. Computational studies on interfacial reactivity, such as first-principles techniques, have also long been limited by computational limitations. Recent advances using neural-network potential molecular dynamics simulations are allowing significantly larger systems and longer timescales to be simulated at a significantly reduced computational cost without loss of accuracy. In this study, the chemical stability of the glass-ceramic Na<inf>3</inf>PS<inf>4</inf> solid-state electrolyte with the sodium metal electrode is investigated through a combined total trajectory analysis computational and experimental approach. PS<inf>4</inf> groups in the Na<inf>3</inf>PS<inf>4</inf> material were found to decompose sequentially into PS<inf>3</inf>, PS<inf>2</inf>, PS, and phosphide and sulfide species through the insertion of sodium atoms. Whereas the decomposition is thermodynamically favored, it is kinetically hindered due to steric effects in the PS<inf>3</inf> intermediate. Machine learning-assisted analysis was found to be able to visualize the reactivity tendencies of individual element types. The formed SEI layer exhibited a good chemical stability and a low electronic conductivity. These findings provide new design principles to optimize and develop new solid-state electrolytes with an increased chemical stability toward the sodium metal electrode. © 2023 The Authors. Published by American Chemical Society.

### 总序号 21 / 274｜RE021
- ZoteroKey: E79NDDIZ
- 相关性等级: B
- 发表年份: 2024
- 作者: Bin Jassar, M.; Michel, C.; Abada, S.; De Bruin, T.; Tant, S.; Nieto-Draghi, C.; Steinmann, S.N.
- 标题: A perspective on the molecular modeling of electrolyte decomposition reactions for solid electrolyte interphase growth in lithium-ion batteries
- 期刊: Advanced Functional Materials
- DOI: 10.1002/adfm.202313188
- 摘要: The solid electrolyte interphase (SEI) is a thin heterogeneous layer formed at the anode/electrolyte interface in lithium-ion batteries as a consequence of the reduction of the electrolyte. The initial formation of the SEI inhibits the direct contact between the electrode and the electrolyte and thus protects the battery. However, the composition, structure, and size of the SEI evolve over time and the growth of the SEI is considered the primary mechanism leading to the gradual deterioration of the battery performance. Despite the importance of the SEI and its growth, the atomistic understanding of the underlying elementary reaction steps remains partial. Molecular modeling of the electrolyte decomposition is key to gain detailed insights that are complementary to experiments for the reactions occurring in this heterogenous interphase. In this perspective, the electron transport mechanisms are first described from the anode to the electrolyte through the SEI and highlight the importance of the inorganic/organic interface within the heterogeneous SEI: it is where the electrolyte decomposition reactions are likely to occur. Finally, a view is provided on the current progress on molecular modeling techniques (e.g., Density Functional Theory, force fields, machine learning potentials) of the SEI and the challenges each method faces. © 2024 The Authors. Advanced Functional Materials published by Wiley-VCH GmbH.

### 总序号 22 / 274｜RE022
- ZoteroKey: 2L2VZWHB
- 相关性等级: B
- 发表年份: 2025
- 作者: Borshon, I.Z.; Jabbari, V.; Kingston, T.A.; Shahbazian-Yassar, R.; Yurkiv, V.
- 标题: Deep learning analysis of solid-electrolyte interphase microstructures in lithium-ion batteries
- 期刊: Advanced Materials Interfaces
- DOI: 10.1002/admi.202500558
- 摘要: A comprehensive understanding of the solid-electrolyte interphase (SEI) in lithium-ion batteries is crucial for improving energy efficiency, battery performance, and safety. In this study, a transformer-based instance segmentation framework, integrating deep convolutional neural networks is introduced with a feature pyramid network (FPN), to quantitatively analyze High-Resolution Transmission Electron Microscopy (HRTEM) images and explain the complex microstructural features of the SEI. The model is trained on a dataset of simulated HRTEM images generated using Density Functional Theory (DFT)-optimized grain boundary (GB) structures and calibrated with experimental microscope parameters. The model achieves robust segmentation performance, with training and validation mean intersection over union (mIOU) values of 0.98 and 0.96, respectively. On unseen test data, the model attains mean area match (AM) scores of 91.4% for GBs, 92.3% for Li<inf>2</inf>CO<inf>3</inf>, 91.7% for LiF, 88.7% for LiOH, and 88.6% for Li<inf>2</inf>O. These quantitative results highlight the model's high fidelity and its ability to capture subtle variations in crystallographic orientations and material contrasts. By enabling detailed, statistically grounded segmentation of SEI components, the approach offers valuable insights into ion transport and degradation mechanisms, paving the way for more resilient and efficient energy storage solutions. © 2025 The Author(s). Advanced Materials Interfaces published by Wiley-VCH GmbH.

### 总序号 23 / 274｜RE023
- ZoteroKey: KXWML2DC
- 相关性等级: A
- 发表年份: 2024
- 作者: Cao, C.; Carbone, M.R.; Komurcuoglu, C.; Shekhawat, J.S.; Sun, K.; Guo, H.; Liu, S.; Chen, K.; Bak, S.-M.; Du, Y.; Weiland, C.; Tong, X.; Steingart, D.A.; Yoo, S.; Artrith, N.; Urban, A.; Lu, D.; Wang, F.
- 标题: Atomic insights into the oxidative degradation mechanisms of sulfide solid electrolytes
- 期刊: Cell Reports Physical Science
- DOI: 10.1016/j.xcrp.2024.101909
- 摘要: Electrochemical degradation of solid electrolytes is a major roadblock in the development of solid-state batteries. Combining X-ray absorption spectroscopy characterization, first-principles simulations, and machine learning, here we report the atomic-scale oxidative degradation mechanisms of sulfide electrolytes using Li<inf>3</inf>PS<inf>4</inf> (LPS) as a model system. The degradation begins with a decrease of Li neighbor affinity to S atoms, followed by the formation of S-S bonds as the PS<inf>4</inf> tetrahedron deforms. After the first cycle, the PS<inf>4</inf> motifs become strongly distorted, and PS<inf>3</inf> motifs start to form. The distortion of PS<inf>4</inf> and the formation of S-S bonds are correlated with an increased interfacial impedance. We identify the spectral fingerprints of the local structural evolution and use them as a proxy for the electrochemical stability of phosphorus sulfide electrolytes, as demonstrated in argyrodite Li<inf>6</inf>PS<inf>5</inf>Cl. This study provides guidance for controlling macroscopic reactions through microstructural engineering and can advance the rational design of sulfide electrolytes. © 2024 The Authors

### 总序号 24 / 274｜RE024
- ZoteroKey: EBETTLW8
- 相关性等级: A
- 发表年份: 2024
- 作者: Chaney, G.; Golov, A.; van Roekeghem, A.; Carrasco, J.; Mingo, N.
- 标题: Two-step growth mechanism of the solid electrolyte interphase in argyrodyte/Li-metal contacts
- 期刊: ACS Applied Materials & Interfaces
- DOI: 10.1021/acsami.4c02548
- 摘要: The structure and growth of the solid electrolyte interphase (SEI) region between an electrolyte and an electrode is one of the most fundamental yet less well-understood phenomena in solid-state batteries. We present an atomistic simulation of the SEI growth for one of the currently promising solid electrolytes (Li<inf>6</inf>PS<inf>5</inf>Cl), based on ab initio-trained machine learning interatomic potentials, for over 30,000 atoms during 10 ns, well beyond the capabilities of conventional molecular dynamics. This unveils a two-step growth mechanism: a Li-argyrodite chemical reaction leading to the formation of an amorphous phase, followed by a kinetically slower crystallization of the reaction products into a 5Li<inf>2</inf>S·Li<inf>3</inf>P·LiCl solid solution. The simulation results support the recent, experimentally founded hypothesis of an indirect pathway of electrolyte reduction. These findings shed light on the intricate processes governing SEI evolution, providing a valuable foundation for the design and optimization of next-generation solid-state batteries. © 2024 American Chemical Society.

### 总序号 25 / 274｜RE025
- ZoteroKey: G3YA6245
- 相关性等级: D
- 发表年份: 2019
- 作者: Chang, Z.; Xinjun, C.
- 标题: The impact of environmental factors on stock-recruitment relationship of spotted mackerel-based on bayesian model averaging method
- 期刊: Haiyang Xuebao
- DOI: 10.3969/j.issn.0253-4193.2019.02.009
- 摘要: Spotted mackerel (Scomber australasicus) is an important pelagic and economic species in northwest Pacific. The life cycle is relatively short, and the stock resources is obviously affected by the recruitment. It is important to know the recruitment of spotted mackerel for the stock resources and sustainable utilization. The data include 6 factors which are sea surface temperature of first spawning ground (SST1), sea surface temperature of second spawning ground(SST2), sea surface temperature of feeding ground (SST3), tidal range (TR), Pacific decadal oscillation(PDO) and spawning stock biomass(SSB), all factors and recruitment are used to build the forecasting model. The Bayesian model averaging (BMA) not only give us the importance of the factors in explaining the recruitment, but also can predict the recruitment. The result shows the spawning stock biomass is most important factor for recruitment with long and stable explanatory ability, the second is SST3, which may be due to the fact that supplemental groups lived longer in the feeding grounds and the temperature of the feeding grounds had a greater impact on the growth and survival of larvae or eggs. Meanwhile, PDO, TR, SST2 and SST1 are also important for recruitment models. The forecast, based on BMA which takes the advantages of each model into consideration, is better than single models, and can be used for the recruitment prediction of spotted mackerel. © 2019, Editorial Office of Haiyang Xuebao. All rights reserved.

### 总序号 26 / 274｜RE026
- ZoteroKey: FWX5CDGY
- 相关性等级: B
- 发表年份: 2022
- 作者: Chen, B.-R.; Walker, C.M.; Kim, S.; Kunz, M.R.; Tanim, T.R.; Dufek, E.J.
- 标题: Battery aging mode identification across NMC compositions and designs using machine learning
- 期刊: Joule
- DOI: 10.1016/j.joule.2022.10.016
- 摘要: A comprehensive understanding of lithium-ion battery (LiB) lifespan is the key to designing durable batteries and optimizing use protocols. Although battery lifetime prediction methods are flourishing, diagnosis of the root causes of aging and degradation have not yet been well developed nor studied for a broad mixture of designs and use cases. Here, we create a machine-learning (ML)-based framework that distinguishes aging modes using multiple electrochemical signatures recorded cycle-by-cycle. The predominant aging behaviors include a combination of loss of active materials in cathode (LAM<inf>PE</inf>) and a loss of Li inventory (LLI) in Li plating or solid electrolyte interphase (SEI) formation, manifested from 44 batteries representing two cathode chemistries, two electrode loadings, and five charging rates. The aging mode classification accuracy is 86% using features within the first 50 cycles and increases to 88% beyond 225 cycles. The same features can quantify the percentage of end-of-life LAM<inf>PE</inf> with only 4.3% of error. © 2022 Elsevier Inc.

### 总序号 27 / 274｜RE027
- ZoteroKey: RDFUM8YR
- 相关性等级: D
- 发表年份: 2025
- 作者: Chen, Y.; Jiang, J.
- 标题: UAV visual localization via integrated steerable semantic feature learning and density-based clustering
- 期刊: IEEE Transactions on Circuits and Systems for Video Technology
- DOI: 10.1109/TCSVT.2025.3539383
- 摘要: Unmanned aerial vehicles (UAVs) visual localization capabilities provide a promising solution for ensuring reliable navigation, especially in environments where Global Navigation Satellite System (GNSS) signals are obstructed or unavailable. It can be implemented without reliance on external signals or additional equipments. However, significant changes in the appearance of the ground surface, as well as variations in illumination, rotation, and viewpoint, make the matching between UAV imagery and reference satellite images challenging. In this study, a UAV visual localization method based on deep learning features with steerable semantic information and density-based clustering is proposed to enhance the robustness and accuracy of localization. The proposed lightweight semantic-aware steerable feature extraction network (SemSNet) integrates a multilevel reduced semantic segmentation block (MR-SSB) to extract local features with rotation-invariant semantic and structural information. MR-SSB learns pixel-level semantic features domain adaptively by leveraging semantic information from an off-the-shelf semantic segmentation network combined with a semantic label remapping technique. During the matching phase, a hybrid density-based clustering integrating multiple Gaussian models (MGMDBC) identifies corresponding reference regions to maximize covisibility. Experiments conducted on public and self-collected challenging UAV datasets demonstrate that our method can effectively overcome severe changes in viewpoint and ground surface. Our method achieves a minimal average localization error of under 5 m and a maximum improvement of 6.38 m in accuracy compared to previous models. © 1991-2012 IEEE.

### 总序号 28 / 274｜RE028
- ZoteroKey: HKKI3BLA
- 相关性等级: A
- 发表年份: 2021
- 作者: Choi, E.; Jo, J.; Kim, W.; Min, K.
- 标题: Searching for mechanically superior solid-state electrolytes in Li-ion batteries via data-driven approaches
- 期刊: ACS Applied Materials & Interfaces
- DOI: 10.1021/acsami.1c07999
- 摘要: Li-ion solid-state electrolytes (SSEs) have great potential, but their commercialization is limited due to interfacial contact stability issues and the formation and growth of dendrites. In this study, a machine learning regression algorithm was implemented to screen for mechanically superior SSEs among 17,619 candidates. Elasticity information (14,238 structures) was imported from an available database, and their machine learning descriptors were constructed using physiochemical and structural properties. A surrogate model for predicting the shear and bulk moduli exhibited R2 values of 0.819 and 0.863, respectively. The constructed model was applied to predict the elastic properties of potential SSEs, and first-principles calculations were conducted for validation. Furthermore, the application of an active learning process, which reduced the prediction uncertainty, was clearly demonstrated to improve the R2 score from approximately 0.6-0.8 by adding only 32-63% of new data sets depending on the type of modulus. We believe that the current model and additional data sets can accelerate the process of finding optimal SSEs to satisfy the mechanical conditions being sought. © 2021 American Chemical Society.

### 总序号 29 / 274｜RE029
- ZoteroKey: ZWGRQJFX
- 相关性等级: D
- 发表年份: 2022
- 作者: Choi, H.-S.; Lee, Y.-J.; Park, H.; Cho, W.-J.
- 标题: Biocompatible potato-starch electrolyte-based coplanar gate-type artificial synaptic transistors on paper substrates
- 期刊: International journal of molecular sciences
- DOI: 10.3390/ijms232415901
- 摘要: In this study, we propose the use of artificial synaptic transistors with coplanar-gate structures fabricated on paper substrates comprising biocompatible and low-cost potato-starch electrolyte and indium–gallium–zinc oxide (IGZO) channels. The electrical double layer (EDL) gating effect of potato-starch electrolytes enabled the emulation of biological synaptic plasticity. Frequency dependence measurements of capacitance using a metal-insulator-metal capacitor configuration showed a 1.27 μF/cm2 at a frequency of 10 Hz. Therefore, strong capacitive coupling was confirmed within the potato-starch electrolyte/IGZO channel interface owing to EDL formation because of internal proton migration. An electrical characteristics evaluation of the potato-starch EDL transistors through transfer and output curve resulted in counterclockwise hysteresis caused by proton migration in the electrolyte; the hysteresis window linearly increased with maximum gate voltage. A synaptic functionality evaluation with single-spike excitatory post-synaptic current (EPSC), paired-pulse facilitation (PPF), and multi-spike EPSC resulted in mimicking short-term synaptic plasticity and signal transmission in the biological neural network. Further, channel conductance modulation by repetitive presynaptic stimuli, comprising potentiation and depression pulses, enabled stable modulation of synaptic weights, thereby validating the long-term plasticity. Finally, recognition simulations on the Modified National Institute of Standards and Technology (MNIST) handwritten digit database yielded a 92% recognition rate, thereby demonstrating the applicability of the proposed synaptic device to the neuromorphic system. © 2022 by the authors.

### 总序号 30 / 274｜RE030
- ZoteroKey: TSCLU3TX
- 相关性等级: B
- 发表年份: 2023
- 作者: Chun, G.H.; Gong, S.H.; Kim, H.-S.; Shim, J.H.; Yu, S.
- 标题: Enhancing the interfacial stability of all-solid-state high-energy sodium-ion batteries by coating materials: first principles calculations
- 期刊: Applied Surface Science
- DOI: 10.1016/j.apsusc.2023.156479
- 摘要: All-solid-state batteries are promising next-generation batteries owing to their enhanced safety and high energy density. Recently, all-solid-state sodium-ion batteries have broadly investigated owing to low price and abundance of sodium. Various types of solid electrolytes (SEs) exhibiting high ionic conductivities have been investigated for all-solid-state Na-ion batteries. However, a few studies have been reported for the interfacial stability of sodium SEs against high-energy cathode materials. In this study, we systematically investigated the interfacial stability between ten sodium superionic conductors and 16 high-energy oxide cathode materials. The calculation results indicated that sodium sulfide and selenide SEs generally exhibit chemical incompatibility with cathode materials, suggesting that interfacial coating should be employed to alleviate the interfacial reaction. We utilized high-throughput screening process to identify promising coating materials between sodium SEs and cathode materials. Eight compounds from 7,398Na-containing compounds were screened as promising coating materials, which considerably reduced the chemical reactivity at the interface. The findings of this study can provide design strategies for the all-solid-state sodium-ion batteries. © 2023

### 总序号 31 / 274｜RE031
- ZoteroKey: GDISASXA
- 相关性等级: B
- 发表年份: 2022
- 作者: Chun, G.H.; Shim, J.H.; Yu, S.
- 标题: Computational investigation of the interfacial stability of lithium chloride solid electrolytes in all-solid-state lithium batteries
- 期刊: ACS Applied Materials & Interfaces
- DOI: 10.1021/acsami.1c22104
- 摘要: All-solid-state Li-ion batteries (ASSLIBs) with solid electrolytes (SEs) are promising next-generation batteries owing to their high energy density and high safety. Recently, lithium chloride SEs have attracted increasing attention because of their high ionic conductivity and broad electrochemical stability window. However, only a few studies have been reported for the application of lithium chloride SEs in high-energy ASSLIBs employing lithium metal anodes and high-voltage cathode materials. This study examines the interfacial stability of lithium chloride SEs toward lithium metal anodes and high-voltage cathode materials using first-principles calculations. Calculation results indicate the chemical instability of lithium chloride SEs toward lithium metal anodes. Metallic phases are formed by reduction reactions resulting in the continuous decomposition of lithium chloride SEs. In addition, lithium chloride SEs exhibit high reactivity toward high-voltage cathode materials, resulting in interfacial resistance by decomposition reactions. Computational screening is performed to explore coating materials to stabilize the interfaces, demonstrating that binary halides are appropriate for the anode and 54 compounds are discovered for the cathode. Among the coating materials for the cathode, several ternary oxides such as LiAl5O8, Li2MoO4, and LiTaO3 are found to be promising for enhancing the interfacial stability between lithium chloride SEs and high-voltage cathode materials. © 2021 American Chemical Society.

### 总序号 32 / 274｜RE032
- ZoteroKey: 5TUTLV7J
- 相关性等级: A
- 发表年份: 2021
- 作者: Cipollone, D.; Yang, H.; Yang, F.; Bright, J.; Liu, B.; Winch, N.; Wu, N.; Sierros, K.A.
- 标题: 3D printing of an anode scaffold for lithium batteries guided by mixture design-based sequential learning
- 期刊: Journal of Materials Processing Technology
- DOI: 10.1016/j.jmatprotec.2021.117159
- 摘要: The application of safe, high energy-density solid-state lithium (Li) metal batteries is hindered by dendrite growth, poor interfacial contact, and side reactions between the Li metal and the solid-state ceramic electrolyte. The use of a three-dimensional (3D) porous copper (Cu) scaffold has shown to be an effective solution to enabling a Li metal anode. However, it is difficult to fabricate such 3D structures rapidly and controllably. Herein, a 3D printing approach has been developed to fabricate a 3D anode structure with controlled dimension, geometry, and chemical composition. In addition, mixture design-based sequential learning is used to guide design and optimization of the printing ink formula as well as the rheological and operating parameters of the 3D printing process. Inks are patterned directly onto the NASICON-type Li<inf>1+x</inf>Al<inf>x</inf>3+M<inf>2−x</inf>4+(PO<inf>4</inf>)<inf>3</inf> (LATP) electrolyte, yielding scaffolds with a range of pore sizes. The printed scaffolds and the electrode-electrolyte interface are characterized using symmetric cell cycling, X-ray photoelectron spectroscopy, and scanning electron microscopy. The characterization results show that the 3D printed structure benefits both interfacial stability and the suppression of lithium dendrite growth. The Li|Cu@LATP@Cu|Li symmetrical cell with a 3D printed Cu scaffold exhibits a polarization voltage of 60 mV at a current density of 0.05 mA/cm2. This work shows that machine learning based on experimental design and statistical analysis leads to reduced experimental effort in optimizing the 3D printing process. © 2021 Elsevier B.V.

### 总序号 33 / 274｜RE033
- ZoteroKey: I9FDILQY
- 相关性等级: C
- 发表年份: 2021
- 作者: Crawford, A.J.; Choi, D.; Balducci, P.J.; Subramanian, V.R.; Viswanathan, V.V.
- 标题: Lithium-ion battery physics and statistics-based state of health model
- 期刊: Journal of Power Sources
- DOI: 10.1016/j.jpowsour.2021.230032
- 摘要: A pseudo-2d model using COMSOL Multiphysics® software simulates performance degradation of Li-ion batteries when subjected to peak shaving grid service. Multiple degradation pathways are considered, including solid electrolyte interphase (SEI) formation and breakdown, cathode dissolution and its effect on SEI formation. The model is validated by simulating commercial cell performance. We develop a global model simulating performance across all chemistries, along with a model treating chemistries individually. There is good agreement between these two models for various optimization parameters such as SEI equilibrium potential, cathode dissolution exchange current density, solvent diffusivity in the SEI and SEI ionic conductivity. To circumvent time constraints related to the COMSOL model, a 0d global model is developed, which fits data well. Good agreement for various optimization parameters is obtained among the COMSOL global & individual chemistry models and the 0-d model. A top-down, statistics-based model using current, voltage, and anode expansion rate as degradation predictors is developed using insights from the physics-based model. This model predicts degradation for multiple grid services and electric vehicle drive cycles with high accuracy and provides the pathway to develop an efficient battery management system combining machine learning and findings from computationally intensive physics-based algorithms. © 2021

### 总序号 34 / 274｜RE034
- ZoteroKey: A84S2DUP
- 相关性等级: D
- 发表年份: 2025
- 作者: Cui, T.; Zhang, L.; Yan, H.; Cao, Y.; Li, R.; Yang, Z.; Wang, J.-Q.; Xiao, G.
- 标题: Transient thermomechanical response of an electrolyte supported planar solid oxide electrolysis cell under dynamic loading conditions
- 期刊: Energy and AI
- DOI: 10.1016/j.egyai.2025.100590
- 摘要: Solid oxide electrolysis cells (SOECs) offer high efficiency, noble-metal-free construction, and broad power adaptability, making them promising for large-scale green hydrogen production integrated with renewable energy. However, the intermittency of renewable energy induces spatial and temporal gradients in temperature and electrochemical fields of the cell, leading to stress concentrations and potential mechanical failure. Understanding the transient thermomechanical response during dynamic loading of a SOEC is thus crucial for evaluating the electrochemical performance and predicting cell lifetime. While previous studies focused on developing steady-state models to investigate the thermal stress in the cell, we develop a transient multi-physics model to capture the coupled thermo–electro–chemo–mechanical behavior of an electrolyte-supported planar SOEC under dynamic operating conditions. Numerical simulations are performed with varying power control strategies, heating rates and water vapor molar fractions. Results reveal that the electrolyte layer consistently experiences the highest average maximum principal stress and failure risk. Stepped current density control induces a higher heating rate and thermal stress compared to stepped voltage control. Additionally, a slower water molar fraction decline reduces electrochemical reaction and heat absorption rates, leading to a slower temperature rise and reduced thermal stress. To enable rapid and accurate prediction of critical thermomechanical responses, a Random Forest Regression model is trained on simulation data using gas inlet heating rate as input. The model accurately predicts temperature and stress in the electrolyte layer and demonstrates strong generalization on unseen scenarios. The integration of high-fidelity physics-based modeling and machine learning provides a foundation for intelligent SOEC control and real-time optimization, enhancing system reliability and extending operational lifetime under renewable energy operation. © 2025

### 总序号 35 / 274｜RE035
- ZoteroKey: 33P9LK5F
- 相关性等级: D
- 发表年份: 2026
- 作者: Dai, J.; Ji, C.; Du, H.; Liu, C.; Zhai, C.; Sun, W.; Liu, Y.
- 标题: Multi-scale modeling framework for lithium-ion battery performance evaluation and electrode structure optimization
- 期刊: Journal of Energy Storage
- DOI: 10.1016/j.est.2025.119567
- 摘要: Lithium-ion batteries have been considered as a significant component in the modern energy structure. The capacity retention during long-term operation and the charging efficiency under fast charging conditions need to be improved for the further development of lithium-ion batteries. These macroscopic performances are strongly correlated to the mesoscopic electrode morphology and the microscopic reactions on the electrode particle surfaces. However, the complex interaction among the factors in different scale has not been adequately explored in previous studies. In this work, a multi-scale battery model is constructed to investigate the impact mechanisms of solid electrolyte interface (SEI) growth, lithium deposition, and electrode morphology on the long-term operational performance of lithium-ion batteries. Furthermore, an electrode structure optimization framework is established by combining Bayesian optimization method with the multi-scale model. The electrode porosity and particle size are optimized simultaneously to achieve a better comprehensive performance. Specifically, the performance in terms of charging efficiency, storage capacity, and capacity retention rate are improved by 56 %, 13 % and 82 % respectively compared with the initial mean level. This framework is a promising one for investigating the effect of electrode microstructure on battery performance and optimizing the electrode structure to design high-performance batteries. © 2025 Elsevier Ltd

### 总序号 36 / 274｜RE036
- ZoteroKey: DVX5D23Z
- 相关性等级: B
- 发表年份: 2024
- 作者: das Goswami, B.R.; Abdisobbouhi, Y.; Du, H.; Mashayek, F.; Kingston, T.A.; Yurkiv, V.
- 标题: Advancing battery safety: integrating multiphysics and machine learning for thermal runaway prediction in lithium-ion battery module
- 期刊: Journal of Power Sources
- DOI: 10.1016/j.jpowsour.2024.235015
- 摘要: The safety concerns associated with lithium-ion batteries (LIBs) have led to the development of a novel framework combining advanced machine learning (ML) techniques with multiphysics modeling. Herein, we report an ML framework aiming to predict the occurrence of thermal runaway (TR) in the LIB module by employing a multiphysics model that incorporates thermal, electrochemical, and degradation sub-models. The focus of this research lies in understanding the degradation phenomenon associated with the breakdown of the solid electrolyte interface (SEI) on the negative electrode, which can trigger TR. The developed multiphysics model enables the investigation of electrochemical and degradation processes within batteries under various conditions, including constant charge/discharge and driving cycles. To capture the spatio-temporal temperature change, a graph neural network (GNN) for spatial change is coupled with a Long Short-Term Memory (LSTM) network for temporal evolution to form an integrated framework. The results demonstrate the high accuracy of the ML model in predicting battery temperatures in a module based on spatial and temporal temperature data obtained from temperature sensors attached to the batteries, hence, offering a means to detect TR before it occurs by identifying potential thermal hotspots. © 2024 Elsevier B.V.

### 总序号 37 / 274｜RE037
- ZoteroKey: B3K9Y6HU
- 相关性等级: C
- 发表年份: 2024
- 作者: Datta, J.; Koratkar, N.; Datta, D.
- 标题: Unlocking the potential of open-tunnel oxides: DFT-guided design and machine learning-enhanced discovery for next-generation industry-scale battery technologies
- 期刊: Energy Advances
- DOI: 10.1039/d4ya00014e
- 摘要: Lithium-ion batteries (LIBs) are ubiquitous in everyday applications. However, lithium (Li) is a limited resource on the planet and, therefore, not sustainable. As an alternative to lithium, earth-abundant and cheaper multivalent metals such as aluminum (Al) and calcium (Ca) have been actively researched in battery systems. However, finding suitable intercalation hosts for multivalent-ion batteries is urgently needed. Open-tunneled oxides represent a specific category of microparticles distinguished by the presence of integrated one-dimensional channels or nanopores. This work focuses on two promising open-tunnel oxides: niobium tungsten oxide (NTO) and molybdenum vanadium oxide (MoVO). The MoVO structure can accommodate a larger number of multivalent ions than NTO due to its larger surface area and different shapes. Specifically, the MoVO structure can adsorb Ca, Li, and Al ions with adsorption potentials ranging from around 4 to 5 eV. However, the adsorption potential for hexagonal channels of Al ions drops to 1.73 eV due to the limited channel area. The NTO structure exhibits an insertion/adsorption potential of 4.4 eV, 3.4 eV, and 0.9 eV for one Li, Ca, and Al, respectively. Generally, Ca ions are more readily adsorbed than Al ions in both MoVO and NTO structures. Bader charge analysis and charge density plots reveal the role of charge transfer and ion size in the insertion of multivalent ions such as Ca and Al into MoVO and NTO systems. Exploring open-tunnel oxide materials for battery applications is hindered by vast compositional possibilities. The execution of experimental trials and quantum-based simulations is not viable for addressing the challenge of locating a specific item within a large and complex set of possibilities. Therefore, it is imperative to conduct structural stability testing to identify viable combinations with sufficient pore topologies. Data mining and machine learning techniques are employed to discover innovative transition metal oxide materials. This study compares two machine learning algorithms, one utilizing descriptors and the other employing graphs to predict the synthesizability of new materials inside a laboratory setting. The outcomes of this study offer valuable insights into the exploration of alternative naturally occurring multiscale particles that exhibit promising potential for the utilization of multivalent ions in battery-related contexts. © 2024 RSC.

### 总序号 38 / 274｜RE038
- ZoteroKey: JLPYKL3K
- 相关性等级: D
- 发表年份: 2014
- 作者: Dendouga, A.; Oussalah, S.; Thienpont, D.; Lounis, A.
- 标题: Program for the optimization of an OTA for front end electronics based on multi objective genetic algorithms
- 期刊: 
- DOI: 10.1109/MIEL.2014.6842186
- 摘要: The design of an interface to a specific sensor induces costs and design time mainly related to the analog part. So to reduce these costs it should have been standardized like digital electronics. The aim of the present work is the elaboration of a method based on multi objectives genetic algorithms (MOGAS) to allow automated synthesis of analog and mixed systems. This proposed methodology is used to find the optimal dimensional transistor parameters (length and width) in order to obtain operational amplifier performances for analog and mixed CMOS (complementary metal oxide semi-conductor)-based circuit applications. Six performances are considered in this study, DC gain, unity-gain bandwidth, phase margin, power consumption, area, and slew rate. We used the Matlab optimization toolbox to implement the program. Also by using variables obtained from genetic algorithms, the operational transconductance amplifier (OTA) is simulated by using Cadence Virtuoso Spectre circuit simulator in standard TSMC RF 0.18μm CMOS technology. A good agreement is observed between the program optimization and electric simulation. © 2014 IEEE.

### 总序号 39 / 274｜RE039
- ZoteroKey: 9UP4VBDX
- 相关性等级: A
- 发表年份: 2023
- 作者: Deng, B.; Zhong, P.; Jun, K.; Riebesell, J.; Han, K.; Bartel, C.J.; Ceder, G.
- 标题: CHGNet as a pretrained universal neural network potential for charge-informed atomistic modelling
- 期刊: Nature Machine Intelligence
- DOI: 10.1038/s42256-023-00716-3
- 摘要: Large-scale simulations with complex electron interactions remain one of the greatest challenges for atomistic modelling. Although classical force fields often fail to describe the coupling between electronic states and ionic rearrangements, the more accurate ab initio molecular dynamics suffers from computational complexity that prevents long-time and large-scale simulations, which are essential to study technologically relevant phenomena. Here we present the Crystal Hamiltonian Graph Neural Network (CHGNet), a graph neural network-based machine-learning interatomic potential (MLIP) that models the universal potential energy surface. CHGNet is pretrained on the energies, forces, stresses and magnetic moments from the Materials Project Trajectory Dataset, which consists of over 10 years of density functional theory calculations of more than 1.5 million inorganic structures. The explicit inclusion of magnetic moments enables CHGNet to learn and accurately represent the orbital occupancy of electrons, enhancing its capability to describe both atomic and electronic degrees of freedom. We demonstrate several applications of CHGNet in solid-state materials, including charge-informed molecular dynamics in Li<inf>x</inf>MnO<inf>2</inf>, the finite temperature phase diagram for Li<inf>x</inf>FePO<inf>4</inf> and Li diffusion in garnet conductors. We highlight the significance of charge information for capturing appropriate chemistry and provide insights into ionic systems with additional electronic degrees of freedom that cannot be observed by previous MLIPs. © 2023, This is a U.S. Government work and not under copyright protection in the US; foreign copyright protection may apply.

### 总序号 40 / 274｜RE040
- ZoteroKey: 6MQQ8WX3
- 相关性等级: C
- 发表年份: 2025
- 作者: Deng, W.; Le, H.; Nguyen, K.T.P.; Gogu, C.; Medjaher, K.; Morio, J.; Wu, D.
- 标题: A generic physics-informed machine learning framework for battery remaining useful life prediction using small early-stage lifecycle data
- 期刊: Applied Energy
- DOI: 10.1016/j.apenergy.2025.125314
- 摘要: Predicting the remaining useful life (RUL) of fast-charging lithium-ion batteries using early-stage lifecycle data is remains challenging due to limited run-to-failure data and lack of knowledge on battery degradation mechanisms. To address this issue, a generic Physics-Informed Machine Learning (PIML) framework is developed. The PIML framework consists of two parallel branches: a physics-informed (PI) branch and a data-driven branch. The PI branch is a neural network stacked by the linear projection layers with embedded physics knowledge, while the data-driven branch is a task-specific machine-learning model. In addition, a three-step training strategy is introduced, including (1) Training the data-driven branch, (2) Training the PI branch for aligning physical consistency without updating the hyperparameters in the data-driven branch, and (3) Fine-tuning both branches simultaneously to achieve optimal performance. To validate this framework, a physics-based model that represents the growth of solid electrolyte interphase (SEI) and a dilated convolutional neural network are implemented in the PI and data-driven branches, respectively. The solid electrolyte interphase-informed dilated convolutional neural network (SEI-DCN) model is demonstrated on the Stanford–MIT–Toyota-battery dataset. Using only four lifecycle data, the SEI-DCN model achieves very high prediction accuracy compared to standard dilated CNNs and other state-of-the-art models under various testing conditions and lifetime ranges. Moreover, the framework is generalizable to different physics-based battery degradation models. © 2025

### 总序号 41 / 274｜RE041
- ZoteroKey: B2CWCHTQ
- 相关性等级: B
- 发表年份: 2020
- 作者: Deringer, V.L.
- 标题: Modelling and understanding battery materials with machine-learning-driven atomistic simulations
- 期刊: JPhys Energy
- DOI: 10.1088/2515-7655/abb011
- 摘要: The realistic computer modelling of battery materials is an important research goal, with open questions ranging from atomic-scale structure and dynamics to macroscopic phenomena. Quantum-mechanical methods offer high accuracy and predictive power in small-scale atomistic simulations, but they quickly reach their limits when complex electrochemical systems are to be studied-for example, when structural disorder or even fully amorphous phases are present, or when reactions take place at the interface between electrodes and electrolytes. In this Perspective, it is argued that emerging machine learning based interatomic potentials are promising tools for studying battery materials on the atomistic and nanometre length scales, affording quantum-mechanical accuracy yet being many orders of magnitude faster, and thereby extending the capabilities of current battery modelling methodology. Initial applications to solid-state electrolyte and anode materials in lithium-ion batteries are highlighted, and future directions and possible synergies with experiments are discussed. © 2020 The Author(s). Published by IOP Publishing Ltd

### 总序号 42 / 274｜RE042
- ZoteroKey: 6DRF7YUX
- 相关性等级: D
- 发表年份: 2023
- 作者: Ding, D.; Yang, L.; Yu, H.; He, Y.; Li, J.
- 标题: Characterization of the sulfur corrosion of paper-wrapped windings in the terahertz range
- 期刊: IEEE Transactions on Dielectrics and Electrical Insulation
- DOI: 10.1109/TDEI.2022.3226137
- 摘要: Dibenzyl disulfide (DBDS) in mineral insulating oil reacts with the copper wires of windings in the oil-immersed power equipment, thereby decreasing oil-paper insulation properties and even transformer faults. Existing methods applied to detect sulfur corrosion depend mainly on visual observation, which is destructive to the windings. A laboratory study on the characterization of sulfur corrosion in paper-wrapped windings based on reflection terahertz (THz) time-domain spectrum (TDS) is introduced. Test results demonstrate that copper sulfide (Cu2S), a typical corrosion product, shows a significant absorption and scattering in the THz range. Neither the thickness nor the status of insulating paper nor the oxides on the surface of copper conductor greatly influence corrosion detection. The 2-D image of the corrosion morphology of the winding is obtained by X - Y horizontal scanning, and the corrosion degree (CD) of the winding is characterized based on reflection THz-TDS. © 1994-2012 IEEE.

### 总序号 43 / 274｜RE043
- ZoteroKey: CIKZ35BH
- 相关性等级: D
- 发表年份: 2023
- 作者: Ding, Y.
- 标题: Automatic modulation recognition of communication signal based on wavelet transform combined with singular value and NCA-CNN
- 期刊: 
- DOI: 10.1109/WOCC58016.2023.10139354
- 摘要: In communication signal recognition, there are problems such as a tedious feature extraction process and low applicability of extracted features. This paper simulates wireless communication channels and suggests an algorithm that uses nearest neighbor component analysis (NCA) along with convolutional neural networks (CNN) for classification. The algorithm chooses wavelet entropy (WE), wavelet approximate energy ratio (WAER), and the first 2-4 singular values as the core features. Eight different forms of modulations, including GFSK, CPFSK, B-FM, DSB-AM, SSB-AM, BPSK, QPSK and PAM4 would be automatically classified using the technique. According to the experiment results, the average recognition accuracy for the eight signals is 93.6% when the signal-to-noise ratio is 30dB. In addition, this paper also discusses the results and accuracy of the model to identify 6 and 10 types of signal modulation and studies the accuracy of the recognition under different signal-to-noise ratios, verifying the robustness of the model. © 2023 IEEE.

### 总序号 44 / 274｜RE044
- ZoteroKey: WBBRRYP4
- 相关性等级: D
- 发表年份: 2025
- 作者: Dong, M.; Luo, Y.; Lei, W.; Ren, M.; Guo, A.
- 标题: State difference identification method of parallel battery module based on electrochemical impedance spectroscopy
- 期刊: Diangong Jishu Xuebao/Transactions of China Electrotechnical Society
- DOI: 10.19595/j.cnki.1000-6753.tces.241821
- 摘要: Single lithium is used in the form of a battery module in various series and parallel systems after consistency screening to meet high-voltage and significant capacity application demands of power or energy storage systems. Still, during the working process, the battery's solid electrolyte interface (SEI) continuously forms and thickens, contributing to the battery's aging. The existing battery management technology is challenging to identify the module charging and discharging promptly, which can cause thermal runaway accidents, undoubtedly endangering the safe and stable operation of large-scale energy storage. This paper employs a state difference identification method for the parallel battery module based on electrochemical impedance spectroscopy technology. Firstly, this paper aims to design a 0% to 18% state of health difference in the parallel battery modules. The electrochemical impedance spectroscopy of the battery modules is tested. The impedance characteristics of the parallel battery modules are analyzed under various states of charge and state of health. Secondly, Randles' equivalent circuit models are built. Model parameters are fitted based on EIS test results, and relaxation time analysis confirms the accuracy of the model parameters. The suitable equivalent circuit parameters are extracted. Further, Spearman's correlation analysis examines the correlation between the parameters and SOC and SOH. The parameters of strong correlation with SOH and weak correlation with SOC are identified, determining the characteristic parameters for distinguishing the state differences of the parallel battery module. Finally, a support vector machine training model is developed to distinguish between battery states. Measuring experiments were conducted using an electrochemical impedance spectroscopy testing system and a battery charging and discharging cycle system. The batteries were placed in a thermostat to ensure constant temperature conditions. An 18650 ternary lithium-ion battery was selected due to its high energy density and endurance. The samples were pretreated to achieve the best overall performance, using a 0.5C constant current and constant voltage to charge and a 0.2C constant current to discharge five times. The samples were placed in the thermostat for 5 minutes to stabilize the temperature. Then, the samples were measured, and data were collected from 100%SOC to 10%SOC. The conclusions of this study are as follows. (1) The difference in the module can make the real impedance of the EIS in the 0.01～1 Hz band and the imaginary impedance in the 1～100 Hz band show a significant difference. (2) The simulation effect of the Randles equivalent circuit is good, in which R<inf>s</inf>, R<inf>p1</inf>, R<inf>p2</inf>, and the guide Y<inf>1</inf> have high correlation with SOH, which can be used as feature parameters. (3) The support vector machine identification model can effectively identify the state difference of the parallel battery module, and the accuracy reaches 94.12%. The EIS test of the battery module can reflect the state of the internal single battery. This paper develops a battery equivalent circuit model, calculates and determines the characteristic parameters, and constructs an identification model, providing a theoretical basis and technical route for detecting battery states in large-scale battery modules after work extension. © 2025 China Machine Press. All rights reserved.

### 总序号 45 / 274｜RE045
- ZoteroKey: JB6EEDHF
- 相关性等级: A
- 发表年份: 2024
- 作者: Dou, Z.; Duan, H.; Lin, Y.; Xia, Y.; Zheng, M.; Xu, Z.
- 标题: High-throughput screening lithium alloy phases and investigation of ion transport for solid electrolyte interphase layer
- 期刊: Wuli Huaxue Xuebao/ Acta Physico - Chimica Sinica
- DOI: 10.3866/PKU.WHXB202305039
- 摘要: Solid electrolyte interphase (SEI) layers derived from the side reactions between Li metal anode and electrolyte, have great impacts on the electrochemical performance of lithium batteries. In solid-state batteries, SEI layers are also required as the electrical insulators but an ionic conductors, and the mechanical reinforcements for withstanding volume change and suppressing dendritic growth in Li metal anode. Introducing LiF substrates into SEI layers can significantly reduce the electron tunneling ability from Li anode to SEI layer, meanwhile providing the excellent interfacial mechanical strength. However, LiF has a very high energy barrier for ion diffusion, hindering the rapid lithium ion diffusion from SEI layer to lithium anode. Therefore, it is necessary to introduce lithium alloy phases with higher ionic conductivity into the LiF matrix to provide sufficient ion diffusion channels. By the data mining technology, high-throughput first-principle calculation and ab-initio molecular dynamics simulations, this work performed phase diagram and ion diffusion energy barrier calculations to evaluate the thermodynamic stabilities and lithium diffusion abilities of several lithium alloys. 27 lithium alloys that can be used as Li-ion conducting phases in the LiF-based artificial SEI layers are screened. Meanwhile, the structure-function relationship analysis of lithium alloys uncovers that the crystal structure type of lithium alloys has more significant impacts on lithium ion diffusion than alloy elements, that is, lithium alloy __ structures with the space group of I43d and Fm3__m have very excellent lithium ion transport performance, while the diffusion __ channels of lithium alloy structures with the space group of Pm3m and F43__m are narrow, leading to the poor lithium ion transport performance. In addition, this work uncovers a physical image of lithium ion transport in artificial SEI interface, that is, lithium ion diffusion in LiF crystal bulk is quite difficult, while the diffusion resistance at LiF grain boundaries and LiF/LiM alloy interfaces is small. © Editorial office of Acta Physico-Chimica Sinica.

### 总序号 46 / 274｜RE046
- ZoteroKey: 9ZDY9QMA
- 相关性等级: D
- 发表年份: 2022
- 作者: Du, M.; Zhang, J.; Wang, G.; Liu, C.; Wang, Z.
- 标题: Response of bacterial community composition and co-occurrence network to straw and straw biochar incorporation
- 期刊: Frontiers in Microbiology
- DOI: 10.3389/fmicb.2022.999399
- 摘要: Microbial decomposition plays a crucial role in the incorporation of straw and straw biochar (SSB) into soil. Lime concretion black soil (LCBS) is a typical low-medium crop yield soil, and it is also one of the main soil types for grain production in China. However, the link between SSB additions and soil bacterial communities in LCBS remains unclear. This study explored the effects of SSB incorporation on bacterial community composition, structure and co-occurrence network patterns at different soil depths and maize growth stages. The results showed that soil PH, soil organic matter and total nitrogen significantly affected the seasonality and stratification of the soil bacterial community. The composition and diversity of bacterial communities were significantly affected by growth period and treatment rather than soil depth. Specifically, the bacterial community diversity increased significantly with crop growth at 0–20 cm, decreased the relative abundance of Actinobacteria, and increased the relative abundance of Proteobacteria and Acidobacteria. SF (straw with fertilizer) and BF (straw biochar with fertilizer) treatments decreased bacterial community diversity. Co-occurrence networks are more complex in BF, S (straw), and SF treatments, and the number of edge network patterns is increased by 92.5, 40, and 60% at the maturity stage compared with F (fertilizer) treatment, respectively. Moreover, the positive effect of straw biochar on the bacterial network pattern increased with time, while the effect of straw weakened. Notably, we found that rare species inside keystone taxa (Gemmatimonadetes and Nitrospirae) play an indispensable role in maintaining bacterial network construction in LCBS. This study offers a comprehensive understanding of the response of soil bacterial communities to SSB addition in LCBS areas, and provides a reference for further improvement of LCBS productivity. © © 2022 Du, Zhang, Wang, Liu and Wang.

### 总序号 47 / 274｜RE047
- ZoteroKey: N4AFQYT2
- 相关性等级: B
- 发表年份: 2023
- 作者: Ebmeyer, W.; Dholabhai, P.P.
- 标题: High-throughput prediction of oxygen vacancy defect migration near misfit dislocations in SrTiO3/BaZrO3 heterostructures
- 期刊: Materials Advances
- DOI: 10.1039/d3ma00850a
- 摘要: Among their numerous technological applications, semi-coherent oxide heterostructures have emerged as promising candidates for applications in intermediate temperature solid oxide fuel cell electrolytes, wherein interfaces influence ionic transport. Since misfit dislocations impact ionic transport in these materials, oxygen vacancy formation and migration at misfit dislocations in oxide heterostructures are central to their performance as an ionic conductor. Herein, we report high-throughput atomistic simulations to predict thousands of activation energy barriers for oxygen vacancy migration at misfit dislocations in SrTiO<inf>3</inf>/BaZrO<inf>3</inf> heterostructures. Dopants display a noticeable effect as higher activation energies are uncovered in their vicinity. Interface layer chemistry has a fundamental influence on the magnitude of activation energy barriers since they are dissimilar at misfit dislocations as compared to coherent terraces. Lower activation energies are uncovered when oxygen vacancies migrate toward misfit dislocations, but higher energies when they hop away, revealing that oxygen vacancies would get trapped at misfit dislocations and impact ionic transport. The results herein offer atomic scale insights into ionic transport at misfit dislocations and fundamental factors governing the ionic conductivity of thin film oxide electrolytes. © 2024 RSC

### 总序号 48 / 274｜RE048
- ZoteroKey: GCZ2FNK2
- 相关性等级: A
- 发表年份: 2023
- 作者: Eckhardt, J.K.; Kremer, S.; Fuchs, T.; Minnmann, P.; Schubert, J.; Burkhardt, S.; Elm, M.T.; Klar, P.J.; Heiliger, C.; Janek, J.
- 标题: Influence of microstructure on the material properties of LLZO ceramics derived by impedance spectroscopy and brick layer model analysis
- 期刊: ACS Applied Materials & Interfaces
- DOI: 10.1021/acsami.3c10060
- 摘要: Variants of garnet-type Li<inf>7</inf>La<inf>3</inf>Zr<inf>2</inf>O<inf>12</inf> are being intensively studied as separator materials in solid-state battery research. The material-specific transport properties, such as bulk and grain boundary conductivity, are of prime interest and are mostly investigated by impedance spectroscopy. Data evaluation is usually based on the one-dimensional (1D) brick layer model, which assumes a homogeneous microstructure of identical grains. Real samples show microstructural inhomogeneities in grain size and porosity due to the complex behavior of grain growth in garnets that is very sensitive to the sintering protocol. However, the true microstructure is often omitted in impedance data analysis, hindering the interlaboratory reproducibility and comparability of results reported in the literature. Here, we use a combinatorial approach of structural analysis and three-dimensional (3D) transport modeling to explore the effects of microstructure on the derived material-specific properties of garnet-type ceramics. For this purpose, Al-doped Li<inf>7</inf>La<inf>3</inf>Zr<inf>2</inf>O<inf>12</inf> pellets with different microstructures are fabricated and electrochemically characterized. A machine learning-assisted image segmentation approach is used for statistical analysis and quantification of the microstructural changes during sintering. A detailed analysis of transport through statistically modeled twin microstructures demonstrates that the transport parameters derived from a 1D brick layer model approach show uncertainties up to 150%, only due to variations in grain size. These uncertainties can be even larger in the presence of porosity. This study helps to better understand the role of the microstructure of polycrystalline electroceramics and its influence on experimental results. © 2023 The Authors. Published by American Chemical Society.

### 总序号 49 / 274｜RE049
- ZoteroKey: B8ASMBYX
- 相关性等级: D
- 发表年份: 2004
- 作者: Ehn, M.; Nourizad, N.; Bergström, K.; Ahmadian, A.; Nyrén, P.; Lundeberg, J.; Hober, S.
- 标题: Toward pyrosequencing on surface-attached genetic material by use of DNA-binding luciferase fusion proteins
- 期刊: Analytical Biochemistry
- DOI: 10.1016/j.ab.2004.02.005
- 摘要: Mutation detection and single-nucleotide polymorphism genotyping require screening of large samples of materials and therefore the importance of high-throughput DNA analysis techniques is significant. Pyrosequencing is a four-enzyme bioluminometric DNA sequencing technology based on the sequencing-by-synthesis principle. Currently, the technique is limited to simultaneous analysis of 96 or 384 samples. Earlier, attempts to increase the sample capacity were made using micromachined filter chamber arrays where parallel analyses of nanoliter samples could be monitored in real time. We have developed a strategy for specific immobilization of the light-producing enzyme luciferase to the DNA template within a reaction chamber. By this approach, luciferase is genetically fused to a DNA-binding protein (Klenow polymerase or Escherichia coli single-stranded DNA-binding (SSB) protein) and to a purification handle (Z<inf>basic</inf>). The proteins are produced in E. coli and purified using cation and anion exchange chromatography with removal of Z<inf>basic</inf>. The produced proteins have been analyzed using an assay for complete primer extension of DNA templates immobilized on magnetic beads detected by pyrosequencing chemistry. Results from these experiments show that the proteins bind selectively to the immobilized DNA and that their enzymatic domains were active. Z<inf>basic</inf>-SSB-luciferase produced the highest signal in this assay and was further exploited as enzymatic reagent for DNA sequencing. © 2004 Elsevier Inc. All rights reserved.

### 总序号 50 / 274｜RE050
- ZoteroKey: CPSUE5ST
- 相关性等级: D
- 发表年份: 2023
- 作者: Esmaeilpour, M.; Jana, S.; Li, H.; Soleymanibrojeni, M.; Wenzel, W.
- 标题: A solution-mediated pathway for the growth of the solid electrolyte interphase in lithium-ion batteries
- 期刊: Advanced Energy Materials
- DOI: 10.1002/aenm.202203966
- 摘要: Lithium-ion batteries (LIBs) are a widely used battery technology. During the initial LIB cycle, a passivation layer, called the solid electrolyte interphase (SEI), forms on the anode surface, which plays a crucial role in the performance and long-term cyclability of LIBs. The overall mesoscale mechanisms of SEI formation and its composition remain elusive both in experimental and computational approaches. Here a multiscale approach to comprehensively characterize the growth and composition of the SEI based on a chemistry-specific reaction network is presented. Generating an ensemble of over 50 000 simulations representing different reaction conditions, it is found that the organic SEI forms and grows in a solution-mediated pathway by aggregation of SEI precursors far away from the surface via a nucleation process. The subsequent rapid growth of these nuclei leads to the formation of a porous layer that eventually covers the surface. This finding offers a solution to the paradoxical situation that SEI constituents can form only near the surface, where electrons are available, but does not stop growing when this narrow region is covered. The study is able to identify the key reaction parameters that determine SEI thickness, which pave the way to optimize battery performance and lifetime. © 2023 The Authors. Advanced Energy Materials published by Wiley-VCH GmbH.

### 总序号 51 / 274｜RE051
- ZoteroKey: TTRCTEC7
- 相关性等级: C
- 发表年份: 2025
- 作者: Etem, T.
- 标题: Interpretable machine learning for battery health insights: a LIME and SHAP-based study on EIS-derived features
- 期刊: Bulletin of the Polish Academy of Sciences Technical Sciences
- DOI: 10.24425/bpasts.2025.155033
- 摘要: This paper presents a comparative study of interpretable machine learning methods for lithium-ion battery state of health (SOH) estimation using features derived from electrochemical impedance spectroscopy (EIS) and distribution of relaxation times (DRT) analysis. Four DRT peak-area features capturing diffusion (A1), charge-transfer resistance (A2), solid-electrolyte interphase impedance (A3), and ohmic resistance (A4). These serve as inputs to five regression models: linear regression, support vector regression, k-nearest neighbors, random forest, and gradient boosting. All models achieve near-perfect predictive accuracy, demonstrating that these EIS-derived features reliably encode SOH information. To bridge the gap between high performance and transparency, we apply Local Interpretable Model-Agnostic Explanations (LIME) and SHapley Additive exPlanations (SHAP) to quantify both local and global feature importance. Our interpretability analysis reveals a unanimous consensus: the SEI-related feature (A3) dominates SOH predictions, with the charge-transfer feature (A2) as a secondary contributor, while diffusion (A1) and ohmic (A4) features play lesser roles. Cross-model and cross-method agreement underscores the physical validity of these insights and paves the way for integrating transparent, trustworthy SOH estimators into safety-critical battery management systems. © 2025 The Author(s). This is an open access article under the CC BY license (http://creativecommons.org/licenses/by/4.0/)

### 总序号 52 / 274｜RE052
- ZoteroKey: LSIITUCY
- 相关性等级: C
- 发表年份: 2019
- 作者: Evans, R.C.; Nilsson, Z.N.; Sambur, J.B.
- 标题: High-throughput single-nanoparticle-level imaging of electrochemical ion insertion reactions
- 期刊: Analytical Chemistry
- DOI: 10.1021/acs.analchem.9b03487
- 摘要: Nanoparticle electrodes are attractive for electrochemical energy storage applications because their nanoscale dimensions decrease ion transport distances and generally increase ion insertion/extraction efficiency. However, nanoparticles vary in size, shape, defect density, and surface composition, which warrants their investigation at the single-nanoparticle level. Here we demonstrate a nondestructive high-throughput electro-optical imaging approach to quantitatively measure electrochemical ion insertion reactions at the single-nanoparticle level. Electro-optical measurements relate the optical density change of a nanoparticle to redox changes of elements in the particle under working electrochemical conditions. We benchmarked this technique by studying Li-ion insertion in hexagonal tungsten oxide (h-WO<inf>3</inf>) nanorods during chronoamperometry and cyclic voltammetry. Interestingly, the optically detected current response revealed underlying processes that are hidden in the conventional electrochemical current measurements. This imaging technique may be applied to 13 nm particles and a wide range of electrochemical systems such as electrochromic smart windows, batteries, solid oxide fuel cells, and sensors. © 2019 American Chemical Society.

### 总序号 53 / 274｜RE053
- ZoteroKey: 6HJD8KZR
- 相关性等级: B
- 发表年份: 2022
- 作者: Fang, A.; Jia, X.
- 标题: Functional cathode coatings of LiH2PO4 and LiTi2(PO4)3 for solid-state batteries
- 期刊: Journal of Electrochemical Energy Conversion and Storage
- DOI: 10.1115/1.4052464
- 摘要: The interfacial reactivity and resistance between the cathode and the solid-state electrolyte (SSE) of a solid-state battery (SSB) usually lead to quite poor cycling performance and fast capacity decay. Hence, cathode coatings are generally applied to reduce cathode/SSE interfacial impedance in SSBs. In recent years, based on high-throughput screening, several promising coating materials have been recognized. In the present work, density functional theory (DFT) calculations were conducted on LiH<inf>2</inf>PO<inf>4</inf> and LiTi<inf>2</inf>(PO<inf>4</inf>)<inf>3</inf> to examine their characteristics as potential cathode coating materials. It was found that both of these materials had high oxidation potentials (>4.5 V), good chemical stability against the electrolyte and the cathode, reasonable ionic conductivity, and wide bandgaps; therefore, they can be used as outstanding cathode coating materials for SSBs. © © 2021 by ASME.

### 总序号 54 / 274｜RE054
- ZoteroKey: FTQ5XY9Q
- 相关性等级: A
- 发表年份: 2024
- 作者: Feng, L.; Wang, B.; Kim, K.; Wan, L.F.; Wood, B.C.; Heo, T.W.
- 标题: Machine-learning-assisted deciphering of microstructural effects on ionic transport in composite materials: a case study of Li7La3Zr2O12-LiCoO2
- 期刊: Energy Storage Materials
- DOI: 10.1016/j.ensm.2024.103776
- 摘要: The effective diffusivity of ionic species in multiphase materials is critical for the design and function of composite materials for electrochemical energy storage. In practice, effective diffusivity depends sensitively not only on the intrinsic diffusivities of constituting materials but also on their topological arrangement; nevertheless, these coupled contributions are oversimplified in most analytical models. Here, we combine atomistically informed mesoscale modeling and machine learning (ML) analysis to unravel how such features affect effective diffusivity in two-phase composites. Using the Li<inf>7</inf>La<inf>3</inf>Zr<inf>2</inf>O<inf>12</inf>-LiCoO<inf>2</inf> composite solid-state battery cathode as a model system, we compute effective diffusivity for 600 distinct dense polycrystalline microstructures with different topological configurations of grains, grain boundaries, and heterointerfaces. We verify that in addition to atomic-scale variabilities, microstructural feature diversity can significantly impact effective transport properties. Across the ensemble of test microstructures, this often results in bimodal distributions of effective diffusivity that encompass two qualitatively distinct operating mechanisms, which we identify via flux analysis. An ML approach reveals that the most critical determining factors for effective diffusivity are the connectivity of bulk phases and their heterointerfaces. The role of ionic mobility at the heterointerfaces is also discussed. These insights highlight the combined importance of microstructure and interface engineering in tuning the transport properties of ionic species in composite materials. Our framework can also be extended for understanding generic microstructure-property relationships in other complex multiphase materials. © 2024 Elsevier B.V.

### 总序号 55 / 274｜RE055
- ZoteroKey: 7R8IR352
- 相关性等级: B
- 发表年份: 2023
- 作者: Feng, Y.; Lin, L.; Yan, Z.; Zuo, D.; Zhu, Z.; Zeng, L.; Zhu, Y.; Wan, J.
- 标题: Discovery of high entropy garnet solid-state electrolytes via ultrafast synthesis
- 期刊: Energy Storage Materials
- DOI: 10.1016/j.ensm.2023.103053
- 摘要: Multi-elemental functional oxides are crucial for addressing global energy challenges. High entropy oxides (HEO) represent an emerging class of such materials with exceptional performance, attracting significant attention in energy research. However, the concept of high entropy exponentially expands the exploration space of related materials, making the design and discovery of high-performance HEO a challenging task. The synthesis of HEO through a highly efficient and reproducible manner is urgently needed to understand their structure-property relations and develop high-performance materials. In this study, we achieved the ultrafast synthesis of high-entropy garnet Li<inf>7+</inf><inf>a</inf><inf>-</inf><inf>c</inf><inf>-</inf><inf>2</inf><inf>d</inf>La<inf>3</inf>(A3+<inf>a</inf>B4+<inf>b</inf>C5+<inf>c</inf>D6+<inf>d</inf>)O<inf>12</inf> (A=Sc, Y, Bi; B=Zr, Mo, Sn, Te, Hf; C=Nb, Sb, Ta; D=W) in merely tens of seconds. Among the various garnets ranging from unary-garnet to denary-garnet, the quinary-garnet (Li<inf>6.6</inf>La<inf>3</inf>Zr<inf>0.4</inf>Sn<inf>0.4</inf>Sc<inf>0.4</inf>Ta<inf>0.4</inf>-Nb<inf>0.4</inf>O<inf>12</inf>) exhibits the highest ionic conductivity (3.57 × 10−4 S cm−1) and low electronic conductivity (5.26 × 10−9 S cm−1), with a high critical current density (2.4 mA cm−2) in symmetrical cells. Furthermore, via high-throughput screening of the garnet family, we discover the entropy-stabilization effect, where the synthesized garnet products are gradually stabilized into the desired pure cubic phase with increased configuration entropy. Our work demonstrates a significant step towards the rapid and accurate discovery of high-performance energy materials in the vast multi-elemental material space. © 2023 Elsevier B.V.

### 总序号 56 / 274｜RE056
- ZoteroKey: EWHCG9F9
- 相关性等级: A
- 发表年份: 2021
- 作者: Fitzhugh, W.; Chen, X.; Wang, Y.; Ye, L.; Li, X.
- 标题: Solid-electrolyte-interphase design in constrained ensemble for solid-state batteries
- 期刊: Energy & Environmental Science
- DOI: 10.1039/d1ee00754h
- 摘要: Solid-state-batteries (SSBs) represent one of the most promising directions in the energy-storage field. The development of SSBs, however, is currently limited by the complex [electro-]chemical reactions that inevitably occur at the interface of solid-state electrolyte (SSE) particles. Moreover, given the material complexity of such systems, there is no straightforward methodology for addressing these interface instabilities. In this work, a combined high-throughput ab initio computation and machine learning approach is used to study and design solid-state solid-electrolyte-interphase (SEI) with tunable electrochemical stabilities using our unique constrained ensemble description. Machine learning reveals that the ability of a solid-state SEI to be stabilized by the mechanical constriction effect is a nonconvex and nonlinear, but deterministic none-the-less, function of composition. The power of this approach is demonstrated using the interface of glass and ceramic sulfide families of solid-electrolytes. Finally, it is experimentally verified that the designed interfaces, in fact, decompose and electrochemically passivate based on our predictions. This journal is © The Royal Society of Chemistry.

### 总序号 57 / 274｜RE057
- ZoteroKey: F8DR3ACP
- 相关性等级: B
- 发表年份: 2019
- 作者: Fitzhugh, W.; Wu, F.; Ye, L.; Deng, W.; Qi, P.; Li, X.
- 标题: A high-throughput search for functionally stable interfaces in sulfide solid-state lithium ion conductors
- 期刊: Advanced Energy Materials
- DOI: 10.1002/aenm.201900807
- 摘要: Interfacial reactions between ceramic-sulfide solid-electrolytes and common electrodes have remained a major impediment to the development of solid-state lithium-ion batteries. In practice, this means that ceramic-sulfide batteries require a suitable coating material to isolate the electrolyte from the electrode materials. In this work, the interfacial stability of Li<inf>10</inf>SiP<inf>2</inf>S<inf>12</inf> with over 67 000 materials is computationally evaluated. Over 2000 materials that are predicted to form stable interfaces in the cathode voltage range and over 1000 materials for the anode range are reported on and cataloged. LiCoO<inf>2</inf> is chosen as an example cathode material to identify coating compounds that are stable with both Li<inf>10</inf>SiP<inf>2</inf>S<inf>12</inf> and a common cathode. The correlation between elemental composition and multiple instability metrics (e.g., chemical/electrochemical) is analyzed, revealing key trends in, amongst others, the role of anion selection. A new binary-search algorithm is introduced for evaluating the pseudo-phase with improved speed and accuracy. Computational challenges posed by high-throughput interfacial phase-diagram calculations are highlighted as well as pragmatic computational methods to make such calculations routinely feasible. In addition to the over 3000 materials cataloged, representative materials from the anionic classes of oxides, fluorides, and sulfides are chosen to experimentally demonstrate chemical stability when in contact with Li<inf>10</inf>SiP<inf>2</inf>S<inf>12</inf>. © 2019 WILEY-VCH Verlag GmbH & Co. KGaA, Weinheim

### 总序号 58 / 274｜RE058
- ZoteroKey: 6Z3DNIXN
- 相关性等级: C
- 发表年份: 2022
- 作者: Flores, E.; Mozhzhukhina, N.; Li, X.; Norby, P.; Matic, A.; Vegge, T.
- 标题: PRISMA: a robust and intuitive tool for high-throughput processing of chemical spectra**
- 期刊: Chemistry - Methods
- DOI: 10.1002/cmtd.202100094
- 摘要: Here we introduce PRISMA, an open-source tool to rapidly analyse large numbers of spectra into meaningful spectroscopic trends. PRISMA follows a human-in-the-loop workflow, where the user interacts with an intuitive graphical user interface to control multiple steps in the spectrum analysis process: trimming, baseline correction, and peak fitting. The tool outputs the results in an easy-to-read csv format within seconds. We describe the functionalities implemented in PRISMA and test its capabilities with three experimental cases relevant to the study of Electrochemical energy storage and conversion devices: a temperature-dependent Raman measurement of phase transitions, a linear Raman mapping of a graphite composite electrode, and an operando X-ray diffraction experiment of lithium nickel oxide composite battery electrode. The case studies demonstrate the robustness of the app and its ability to unearth insightful trends in peak parameters, which are easier to represent, interpret and further analyse with more advanced techniques. © 2022 The Authors. Published by Wiley-VCH GmbH.

### 总序号 59 / 274｜RE059
- ZoteroKey: AMYVABHS
- 相关性等级: D
- 发表年份: 2024
- 作者: Forero-Saboya, J.; Sathiya, S.
- 标题: Battery types – sodium batteries – low-temperature sodium batteries | electrolytes
- 期刊: 
- DOI: 
- 摘要: Sodium-ion batteries (NIBs) are considered as one of the main complementary energy storage devices to the common Li-ion batteries. The most successful demonstrations of Na-ion batteries rely on non-aqueous electrolytes, based on organic solvents. The development of electrolytes for NIBs faces similar challenges than the lithium case, although some differences exist particularly regarding the instability of the electrode/electrolyte interphases. The similarities and the differences between lithium and sodium with respect to electrolyte chemistry are discussed in this chapter, followed by details on different sodium electrolyte (salt, solvent and additives) in use at present, and possible prospects for future. © 2025 Elsevier Inc. All rights are reserved, including those for text and data mining, AI training, and similar technologies.

### 总序号 60 / 274｜RE060
- ZoteroKey: GYTVK698
- 相关性等级: C
- 发表年份: 2025
- 作者: Fu, L.; Kong, D.; Yang, Q.; He, Y.; Hu, H.
- 标题: Mechanical failure in trench-architectured all-solid-state batteries with composite polymer electrolytes: structural optimization guided by synergistic experimentation and coupled modeling
- 期刊: Physical Chemistry Chemical Physics
- DOI: 10.1039/d5cp02947c
- 摘要: Polymer-based trench-architectured all-solid-state batteries (ASSLIBs) offer exceptional safety and geometric adaptability for medical devices but suffer from stress-driven mechanical degradation at critical interfaces. Within these systems, composite solid polymer electrolytes (CSPE) face severe mechanical integrity challenges due to stress accumulation at trench tips and electrode interfaces. To address this, we integrate synergistic experimentation and coupled electrochemical-mechanical modeling to unravel mechanical failure and guide structural optimization. This study systematically investigates the mechanical properties of CSPE, the electrode and CSPE interfacial bonding performance and electrochemical performance. Based on these systematic experimental data, a coupled electrochemical-mechanical model integrating diffusion induced stress, viscoelastic constitutive laws, and cohesive zone theory was developed to simulate stress evolution and interface failure in trench-architectured ASSLIBs during operation. The simulations identify stress concentration at trench tips and interfacial debonding as dominant degradation mechanisms. Hence, balancing inorganic filler content, increasing trench arc radius and reducing discharge rates are proposed as optimization strategies to mitigate mechanical failure risks. This work establishes a data-driven framework for designing mechanically robust non-layered heteromorphic structural ASSLIBs by synchronizing electrolyte bulk strength, interfacial adhesion and geometric configurations.

### 总序号 61 / 274｜RE061
- ZoteroKey: NH6EMALF
- 相关性等级: B
- 发表年份: 2025
- 作者: Fu, X.; Xiao, R.; Li, H.
- 标题: Screening of zeolite framework sodium ion conductor based on machine learning potential function
- 期刊: Kuei Suan Jen Hsueh Pao/Journal of the Chinese Ceramic Society
- DOI: 10.14062/j.issn.0454-5648.20240746
- 摘要: Introduction All-solid-state batteries (ASSBs), which replace flammable organic-based liquid electrolytes into ion-conducting solids, are expected to address the safety challenges for conventional lithium-ion batteries. Solid-state electrolyte materials as the most important constituent in ASSBs can be classified as oxide, sulfide, and halide solid-state electrolytes according to the anion type in the structural framework. To improve the efficiency of solid-state electrolytes in ion transport, some research efforts focus on the structural features suitable for cation migration events. Zeolite is a type of inorganic crystalline material made up of vertex-connected TO<inf>4</inf> tetrahedra (i.e., T = Si, Al, P, etc.) with ordered microporous structures. They have one-, two-, or three-dimensional channel systems and cation exchange capabilities, which make them ideal for use as fast ion conductors. Zeolite membranes with a close-packed structure have a low electronic conductivity (i.e., 1.5 × 10–10 S/cm), making them an ideal option for solid-state batteries due to the high stability to air components and ability to reduce dendrite growth. In this paper, the molecular dynamics (MD) simulations of zeolite structures of relatively large sizes were accelerated via training a machine learning interatomic potential function (MLIP) with a good generalization ability, in turn screening zeolite structural frameworks suitable for Na+ transport as promising solid-state electrolytes for sodium ions in ASSBs. Methods The zeolite structure was characterized using the Smooth Overlap of Atomic Positions (SOAP) descriptor method provided by a software package named DScribe. Ab initio arithmetic molecular dynamics (AIMD) data used to construct the training dataset were computed by the Vienna Ab initio Simulation Package (VASP). The projector-augmented-wave (PAW) pseudopotential method and the Perdew-Burke-Ernzerhof (PBE) generalized gradient approximation (GGA) function were used for the first-principles calculations, and the centre of the Γ-point in the Brillouin zone was chosen as the k-point, the NVT systematic and the Nosé-Hoover thermostat were used for the simulations, and a Nosé-mass corresponding to a period of 40 time steps was chosen (SMASS = 0, a simulation time-step of 1 fs, and a simulation temperature of 1000 K). The MLIP model was based on the Nosé-Hoover model. The MLIP was fine-tuned based on a pretrained model of the Crystal Hamiltonian Graph Neural Network (CHGNet) with the energy and force calculated by AIMD as target values, and the model was trained with a learning rate of 10–3. The trained CHGNet potential function was embedded into the Atomic Simulation Environment (ASE) library to carry out the MD simulations under the NVT regime with a simulation step of 1 fs and a total simulation duration of 100 ps. Results and discussion The CHGNet pretrained model is based on the first-principles computational data of more than 1.5 million inorganic structures in the Materials program database, and it needs to be fine-tuned via adding the relevant data to achieve the better results when used for the computation of specific systems. To ensure that the data in the training set are applicable to all zeolite structures in the Na–Si–Al–O quaternary, the SOAP descriptors are used to select the ten structures with the differences in structural frameworks for the construction of the dataset, and the model obtained by training is capable of achieving a superior generalization in terms of simulated temperatures and systems. The model is used to select 18 representative structures from 124 zeolite structures for MD simulations at 1200 K. In most of the structures, Na+ is moved slightly and adsorbed to the edge of the pore channel, and only Na+ in ACO framework (ICSD 027717) is able to achieve a high enough mean-square displacement (MSD) of more than 800 Å2, which is extrapolated to obtain a potential barrier of 0.25 eV and an extrapolated room temperature ionic conductivity of 2.66 mS/cm after supplementing the multi-temperature simulation data. This is promising to be investigated as an important zeolite-structured solid-state electrolyte. Conclusions In this work, different structures selected by SOAP descriptors were used to fine-tune the CHGNet potential function model to obtain MLIP with a better generalization ability in the Na–Si–Al–O quaternary system. Using this MLIP for MD simulations indicated that in most of the zeolite structures Na ions could be adsorbed far away from the cavity centre and could not form a continuous transport channel, but the ACO framework (ICSD 027717) with a migration barrier of 0.25 eV and an extrapolated room-temperature ionic conductivity of 2.66 mS/cm occurred. Na+ ions could be transported rapidly with the help of a pore structure, and it could be considered as a solid-state sodium battery electrolyte material for further studies. © 2025 Chinese Ceramic Society. All rights reserved.

### 总序号 62 / 274｜RE062
- ZoteroKey: GYYH9LYE
- 相关性等级: B
- 发表年份: 2020
- 作者: Gao, B.; Jalem, R.; Tateyama, Y.
- 标题: Surface-dependent stability of the interface between garnet Li7La3Zr2O12 and the Li metal in the all-solid-state battery from first-principles calculations
- 期刊: ACS Applied Materials & Interfaces
- DOI: 10.1021/acsami.9b23019
- 摘要: The garnet-type Li<inf>7</inf>La<inf>3</inf>Zr<inf>2</inf>O<inf>12</inf> (LLZO) solid electrolyte is of particular interest because of its good chemical stability under atmospheric condition, suitable for practical all-solid-state batteries (ASSBs). However, recent works observed electrochemical instability at the LLZO/Li interfaces. Herein, we have revealed the origin of the instability by performing a comprehensive first-principles investigation with a high-throughput interface structure search scheme, based on the density functional theory framework. Based on the constructed phase diagrams of low-index surfaces, we found that the coordinatively unsaturated (i.e. coordination number < 6) Zr sites exist widely on the low-energy LLZO surfaces. These undercoordinated Zr sites are reduced once the LLZO surface is in contact with the Li metal, leading to chemical instability of the LLZO/Li interface. Besides, the calculated formation and adhesion energies of interfaces suggest that the Li wettability on the LLZO surface is dependent on the termination structure. The employment of the approaches such as by controlling the synthesis atmosphere are needed for preventing the reduction of LLZO against the Li metal. The present analysis with comprehensive first-principles calculations provides a novel perspective for the rational optimization of the interface between LLZO electrolyte and Li metal anode in the ASSB. © © 2020 American Chemical Society.

### 总序号 63 / 274｜RE063
- ZoteroKey: RQTKQCTH
- 相关性等级: B
- 发表年份: 2021
- 作者: Gasper, P.; Gering, K.; Dufek, E.J.; Smith, K.
- 标题: Challenging practices of algebraic battery life models through statistical validation and model identification via machine-learning
- 期刊: Journal of the Electrochemical Society
- DOI: 10.1149/1945-7111/abdde1
- 摘要: Various modeling techniques are used to predict the capacity fade of Li-ion batteries. Algebraic reduced-order models, which are inherently interpretable and computationally fast, are ideal for use in battery controllers, technoeconomic models, and multi-objective optimizations. For Li-ion batteries with graphite anodes, solid-electrolyte-interphase (SEI) growth on the graphite surface dominates fade. This fade is often modeled using physically informed equations, such as square-root of time for predicting solvent-diffusion limited SEI growth, and Arrhenius and Tafel-like equations predicting the temperature and state-of-charge rate dependencies. In some cases, completely empirical relationships are proposed. However, statistical validation is rarely conducted to evaluate model optimality, and only a handful of possible models are usually investigated. This article demonstrates a novel procedure for automatically identifying reduced-order degradation models from millions of algorithmically generated equations via bi-level optimization and symbolic regression. Identified models are statistically validated using cross-validation, sensitivity analysis, and uncertainty quantification via bootstrapping. On a LiFePO4/Graphite cell calendar aging data set, automatically identified models utilizing square-root, power law, stretched exponential, and sigmoidal functions result in greater accuracy and lower uncertainty than models identified by human experts, and demonstrate that previously known physical relationships can be empirically "rediscovered"using machine learning. © 2021 The Author(s). Published on behalf of The Electrochemical Society by IOP Publishing Limited.

### 总序号 64 / 274｜RE064
- ZoteroKey: IDGDLHY6
- 相关性等级: C
- 发表年份: 2025
- 作者: Gendron, D.M.; Torabi, A.; Wanees, M.; Dsouza, M.S.; Feddersen, B.; Holme, T.
- 标题: Method—a high-throughput technique for unidirectional critical current density testing of solid electrolyte materials
- 期刊: Journal of the Electrochemical Society
- DOI: 10.1149/1945-7111/ada740
- 摘要: Work on solid electrolytes for rechargeable lithium-based batteries is motivated by the potential benefits of lithium-metal anodes for a variety of applications, including electric vehicles. Dendrite formation has been the key challenge preventing commercialization of rechargeable lithium-metal batteries, so establishing, validating, and improving the dendrite resistance of electrolytes is a key enabler of progress in the field. Typical symmetric cycling tests of Li-Li cells introduce operational and theoretical limitations which compromise the data produced and the conclusions which can be drawn from such testing. A high-throughput technique for unidirectional critical current density testing is presented which has allowed the development of a solid electrolyte capable of withstanding current densities of at least 300 mA cm−2. The theoretical and empirical basis for this testing methodology is outlined, results are presented and analyzed, and best practices for critical current density testing of solid electrolyte materials are proposed. © 2025 The Author(s). Published on behalf of The Electrochemical Society by IOP Publishing Limited.

### 总序号 65 / 274｜RE065
- ZoteroKey: 9EJMU47S
- 相关性等级: A
- 发表年份: 2024
- 作者: Grieder, A.; Kim, K.; Wan, L.F.; Chapman, J.; Wood, B.C.; Adelstein, N.
- 标题: Effects of nonequilibrium atomic structure on ionic diffusivity in LLZO: a classical and machine learning molecular dynamics study
- 期刊: Journal of Physical Chemistry C
- DOI: 10.1021/acs.jpcc.4c00171
- 摘要: To improve the performance of electrochemical devices, it is essential to understand the effects of nonequilibrium motifs in solids, such as grain boundaries, amorphous phases, and highly strained regions, on atomic-scale transport and stability. Molecular dynamics simulations are used to explore the combined effect of far-from-equilibrium atomic structures and the choice of interatomic potential on ionic diffusivity predictions for Li<inf>7</inf>La<inf>3</inf>Zr<inf>2</inf>O<inf>12</inf> (LLZO), a promising solid electrolyte for all-solid-state batteries. Amorphization and high strain are considered using both classical Buckingham interatomic potentials and machine learning force fields. We find that both crystalline expansion and amorphization tend to slow diffusion, although the different physical encodings in the two potentials impact the properties in different ways. We trace these variations to a combination of structural and transport factors, the contributions of which are deconvoluted computationally. Graph-based analysis reveals that the variations for amorphous LLZO arise from the connectivity of diffusion pathways within the predicted structures, which generally correlates with diffusivity and is notably higher for structures generated by the machine learning force fields. Our study provides additional insight into the relationship between atomic structure and diffusivity in LLZO, while also highlighting the need for care in choosing and validating potentials to simulate far from equilibrium structures. © 2024 American Chemical Society.

### 总序号 66 / 274｜RE066
- ZoteroKey: XK3RL9HE
- 相关性等级: B
- 发表年份: 2022
- 作者: Guo, H.; Wang, Q.; Urban, A.; Artrith, N.
- 标题: Artificial intelligence-aided mapping of the structure-composition-conductivity relationships of glass-ceramic lithium thiophosphate electrolytes
- 期刊: Chemistry of Materials
- DOI: 10.1021/acs.chemmater.2c00267
- 摘要: Lithium thiophosphates (LPSs) with the composition (Li<inf>2</inf>S)<inf>x</inf>(P<inf>2</inf>S<inf>5</inf>)<inf>1-x</inf>are among the most promising prospective electrolyte materials for solid-state batteries (SSBs), owing to their superionic conductivity at room temperature (>10-3S cm-1), soft mechanical properties, and low grain boundary resistance. Several glass-ceramic (gc) LPSs with different compositions and good Li conductivity have been previously reported, but the relationship among composition, atomic structure, stability, and Li conductivity remains unclear due to the challenges in characterizing noncrystalline phases in experiments or simulations. Here, we mapped the LPS phase diagram by combining first-principles and artificial intelligence (AI) methods, integrating density functional theory, artificial neural network potentials, genetic-algorithm sampling, and ab initio molecular dynamics simulations. By means of an unsupervised structure-similarity analysis, the glassy/ceramic phases were correlated with the local structural motifs in the known LPS crystal structures, showing that the energetically most favorable Li environment varies with the composition. Based on the discovered trends in the LPS phase diagram, we propose a candidate solid-state electrolyte composition, (Li<inf>2</inf>S)<inf>x</inf>(P<inf>2</inf>S<inf>5</inf>)<inf>1-x</inf>(x ∼0.725), that exhibits high ionic conductivity (>10-2S cm-1) in our simulations, thereby demonstrating a general design strategy for amorphous or glassy/ceramic solid electrolytes with enhanced conductivity and stability. © 2022 American Chemical Society.

### 总序号 67 / 274｜RE067
- ZoteroKey: N44H4F89
- 相关性等级: A
- 发表年份: 2024
- 作者: Guo, X.; Wang, Z.; Yang, J.-H.; Gong, X.-G.
- 标题: Machine-learning assisted high-throughput discovery of solid-state electrolytes for Li-ion batteries
- 期刊: Journal of Materials Chemistry A
- DOI: 10.1039/d4ta00721b
- 摘要: The development of high-performance solid-state lithium-ion batteries (LIBs) requires designing solid-state electrolytes (SEs) with high ionic conductivity and excellent electrochemical stability. Here, we report 130 novel materials as promising SEs, identified through large-scale high-throughput calculations. These calculations employed a universal machine-learning interatomic potential (ML-IAP) as a surrogate model for density functional theory (DFT). In calculating the Li+ conductivity of well-known conductors, we found that the universal ML-IAP tends to underestimate the activation energy for Li+ conductivity by about 150 meV compared to DFT calculations. To identify practical SEs, we parameterized screening criteria for key material properties including synthesizability, interfacial stability, and ionic conductivity. We then established a tiered workflow for the accurate and efficient assessment of potential SEs. Additionally, we developed a tree-based ML model to unravel the relationship between structure, chemistry, and conductivity. Our findings indicate that features such as maximum packing efficiency, volume per atom, packing fraction, and differences in electronegativity are crucial in influencing Li+ conduction. This work not only introduces novel SEs vital for the advancement of solid-state LIBs but also showcases the potential of ML in material innovation. © 2024 The Royal Society of Chemistry.

### 总序号 68 / 274｜RE068
- ZoteroKey: IUB8SEF8
- 相关性等级: A
- 发表年份: 2024
- 作者: Harper, A.F.; Huss, T.; Köcher, S.S.; Scheurer, C.
- 标题: Tracking Li atoms in real-time with ultra-fast NMR simulations
- 期刊: Faraday Discussions
- DOI: 10.1039/d4fd00074a
- 摘要: We present for the first time a multiscale machine learning approach to jointly simulate atomic structure and dynamics with the corresponding solid state Nuclear Magnetic Resonance (ssNMR) observables. We study the use-case of spin-alignment echo (SAE) NMR for exploring Li-ion diffusion within the solid state electrolyte material Li<inf>3</inf>PS<inf>4</inf> (LPS) by calculating quadrupolar frequencies of 7Li. SAE NMR probes long-range dynamics down to microsecond-timescale hopping processes. Therefore only a few machine learning force field schemes are able to capture the time- and length scales required for accurate comparison with experimental results. By using a new class of machine learning interatomic potentials, known as ultra-fast potentials (UFPs), we are able to efficiently access timescales beyond the microsecond regime. In tandem, we have developed a machine learning model for predicting the full 7Li electric field gradient (EFG) tensors in LPS. By combining the long timescale trajectories from the UFP with our model for 7Li EFG tensors, we are able to extract the autocorrelation function (ACF) for 7Li quadrupolar frequencies during Li diffusion. We extract the decay constants from the ACF for both crystalline b-LPS and amorphous LPS, and find that the predicted Li hopping rates are on the same order of magnitude as those predicted from the Li dynamics. This demonstrates the potential for machine learning to finally make predictions on experimentally relevant timescales and temperatures, and opens a new avenue of NMR crystallography: using machine learning dynamical NMR simulations for accessing polycrystalline and glass ceramic materials. © The Royal Society of Chemistry 2025.

### 总序号 69 / 274｜RE069
- ZoteroKey: F732X7QB
- 相关性等级: C
- 发表年份: 2021
- 作者: Hatzell, K.B.; Zheng, Y.
- 标题: Prospects on large-scale manufacturing of solid state batteries
- 期刊: MRS Energy and Sustainability - a Review Journal
- DOI: 10.1557/s43581-021-00004-w
- 摘要: Highlights: Widespread deployment of solid state batteries requires facile, high-throughput coating processes. Solid state batteries that utilize energy dense anodes may have similar manufacturing costs as traditional lithium ion batteries. Abstract: Widespread deployment of renewable energy and electrification of transportation are necessary to decrease greenhouse gas emissions. All solid-state batteries that employ a solid electrolyte, instead of a liquid electrolyte, are well suited for energy dense anodes (e.g., Li metal, Si, etc.) and may be capable of extending the current driving range of an electric vehicles by nearly 2 ×. However, to achieve giga-scale capacities relevant to the EV market large-scale manufacturing approaches are necessary. Solid-state batteries are likely to adopt coating techniques and processing approaches similar to solid oxide fuel cells and conventional battery systems. While control over microstructure, interfaces, and thickness are paramount for achieving long lifetimes, processing speed governs cost and scalability. This perspective highlights the state-of-the-art for solid-state battery manufacturing approaches and highlights the importance of utilizing conventional battery manufacturing approaches for achieving price parity in the near term. Decreasing material costs and improving cell architecture (biploar) may further decrease manufacturing costs. Graphic abstract: [Figure not available: see fulltext.] © 2021, The Author(s), under exclusive licence to The Materials Research Society.

### 总序号 70 / 274｜RE070
- ZoteroKey: QQNJPQUR
- 相关性等级: C
- 发表年份: 2020
- 作者: He, R.; Bai, X.; Wei, A.; Zhang, L.; Liu, Z.
- 标题: Electrochemical properties study on NCM622 by in suit modification of Mg and F
- 期刊: 
- DOI: 10.1088/1742-6596/1605/1/012166
- 摘要: With the rapid development of portable electronic products and electric cars, higher requirements are put forward for the performance of high energy density lithium ion battery. Nickel-rich layered metal oxides with higher energy density and lower raw material cost are considered as ideal cathode materials for lithium ion batteries. However, the structural defects and unstable interfacial chemical properties make the electrochemical properties degrade and reduce the safety of the material. Based on the previous work, this project synthesized NCM622 materials by solid phase method, and studied the influence of F, Mg and MgF2 on the comprehensive electrochemical properties of NCM622 materials. The relationship between microstructure and electrochemical properties of the materials was studied.. © 2020 Published under licence by IOP Publishing Ltd.

### 总序号 71 / 274｜RE071
- ZoteroKey: 4ZEVRTUC
- 相关性等级: A
- 发表年份: 2024
- 作者: Heo, G.; Soon, A.; Lee, T.
- 标题: Data-mining fluoride-based solid-state electrolytes for monovalent metal batteries
- 期刊: Journal of Materials Chemistry A
- DOI: 10.1039/d4ta04553j
- 摘要: Developing a high-performance solid-state electrolyte (SSE) for Li and Na metal anodes in high-energy-density batteries involves several challenges, including the need for a material with high ionic conductivity, good mechanical properties, and good compatibility with the anode material. To address these challenges this data-mined study systematically screens and analyzes SSE materials for Li and Na metal batteries (LMBs and NMBs), with a focus on their mechanical deformability - a pivotal yet often-overlooked aspect in high-throughput research. The research employs data-driven materials screening using the Materials Project database, utilizing filters to identify suitable SSEs based on key material-focused requirements, such as low electronic conductivity, chemical and electrochemical (interface) stability, and good mechanical deformability. Our findings reveal that ternary metal fluorides emerge as optimal SSEs for both LMB and NMB systems, exhibiting exceptional mechanical deformability and interfacial stability with the electrodes compared to conventional SSEs. Through machine learning-accelerated molecular dynamics simulations, we efficiently predict and determine the Li and Na ionic diffusivity for the selected fluorides. While most compounds in the refined list have been experimentally synthesized and reported in the literature, the majority of them have not been tested as potential Li or Na-ion conductors. Noteworthy SSE candidates identified include Li<inf>3</inf>ScF<inf>6</inf>, NaPrF<inf>4</inf>, and Na<inf>3</inf>HfF<inf>7</inf>, and these hold great promise for LMB and NMB applications. © 2024 The Royal Society of Chemistry.

### 总序号 72 / 274｜RE072
- ZoteroKey: XCJMWMHU
- 相关性等级: A
- 发表年份: 2022
- 作者: Holekevi Chandrappa, M.L.; Qi, J.; Chen, C.; Banerjee, S.; Ong, S.P.
- 标题: Thermodynamics and kinetics of the cathode-electrolyte interface in all-solid-state Li-S batteries
- 期刊: Journal of the American Chemical Society
- DOI: 10.1021/jacs.2c07482
- 摘要: Lithium-sulfur batteries (LSBs) are among the most promising energy storage technologies due to the low cost and high abundance of S. However, the issue of polysulfide shuttling with its corresponding capacity fading is a major impediment to its commercialization. Replacing traditional liquid electrolytes with solid-state electrolytes (SEs) is a potential solution. Here, we present a comprehensive study of the thermodynamics and kinetics of the cathode-electrolyte interface in all-solid-state LSBs using density functional theory based calculations and a machine learning interatomic potential. We find that among the major solid electrolyte chemistries (oxides, sulfides, nitrides, and halides), sulfide SEs are generally predicted to be the most stable against the S8 cathode, while the other SE chemistries are predicted to be highly electrochemically unstable. If the use of other SE chemistries is desired for other reasons, several binary and ternary sulfides (e.g., LiAlS2, Sc2S3, Y2S3) are predicted to be excellent buffer layers. Finally, an accurate moment tensor potential to study the S8|β-Li3PS4 interface was developed using an active learning approach. Molecular dynamics (MD) simulations of large interface models (>1000s atoms) revealed that the most stable Li3PS4(100) surface tends to form interfaces with S8 with 2D channels and lower activation barriers for Li diffusion. These results provide critical new insights into the cathode-electrolyte interface design for next-generation all-solid-state LSBs. © 2022 American Chemical Society.

### 总序号 73 / 274｜RE073
- ZoteroKey: 9PTCM2FU
- 相关性等级: A
- 发表年份: 2025
- 作者: Hou, W.; Li, D.; Zhang, G.; Li, F.; Ge, H.; Du, A.; Li, Z.; Yang, Q.-H.; Song, K.; Yang, C.
- 标题: Deciphering key features determining electrochemical stability and conductivity of halide solid-state electrolytes
- 期刊: Advanced Functional Materials
- DOI: 10.1002/adfm.202524886
- 摘要: Halide solid-state electrolytes (HSSEs) are promising electrolytes for all-solid-state batteries (ASSBs), benefiting from their high ionic conductivity and compatibility with high-voltage cathodes. However, HSSEs exhibit poor interfacial stability against anodes (such as lithium (Li) metal and Li alloys), and interlayers are commonly introduced to circumvent the interfacial instability, which would reduce the overall energy density. Meanwhile, the underlying factors governing the stability of HSSEs against anodes remain poorly understood. Herein, key predictors of stability against anodes and ionic conductivity are identified using a series of Li<inf>a</inf>ZrCl<inf>b</inf>O<inf>c</inf>Br<inf>d</inf>F<inf>e</inf> (LZOXs) solid-state electrolytes through multi-anion substitution and chemistry-informed machine learning. As a result, the optimal composition, Li<inf>2</inf>ZrCl<inf>4.4</inf>O<inf>0.4</inf>Br<inf>0.4</inf>F<inf>0.4</inf> (LZOX) enables 1500 h of stable cycling in LiAl symmetric cells and achieves 200 cycles at 0.5 C and 600 cycles at 2 C in LiCoO<inf>2</inf> ASSBs without anode interlayers, effectively doubling the cycling life. More importantly, chemistry-informed machine learning deciphers key features—especially electronegativity for interfacial stability and cationic polarization for ionic conductivity—in the design of HSSEs, offering a strategy to develop HSSEs with enhanced compatibility toward high-performance ASSBs. © 2025 Wiley-VCH GmbH.

### 总序号 74 / 274｜RE074
- ZoteroKey: ZU6TXMLN
- 相关性等级: B
- 发表年份: 2019
- 作者: Houchins, G.; Krishnamurthy, D.; Viswanathan, V.
- 标题: The role of uncertainty quantification and propagation in accelerating the discovery of electrochemical functional materials
- 期刊: MRS Bulletin
- DOI: 10.1557/mrs.2019.45
- 摘要: Density functional theory (DFT) has proved to be exceptionally successful in rationalizing trends in activity and functionality for electrochemical functional materials. With continued increases in computing power, there has been an increased interest in high-Throughput materials discovery and design based on a few descriptors to scan the phase space en masse for thousands of potential candidates, which could be made technologically and commercially viable. However, given fundamental accuracy limitations associated with DFT, the success of high-Throughput material discovery efforts has been limited. In this review, we suggest an additional dimension to aid in high-Throughput material discovery related to uncertainty quantification and propagation, which provides a more realistic picture of the likelihood of new candidate materials to improve upon known materials. We demonstrate the approach and its utility through two case studies: (1) electrocatalyst materials for their activity and selectivity for the oxygen reduction reaction, and (2) cathode materials for Li-ion batteries based on Ni-Mn-Co oxides. The ease with which uncertainty quantification and propagation can be incorporated into traditional high-Throughput material discovery with almost no additional computational cost allows for its proposed wide usage. © Materials Research Society 2019 A.

### 总序号 75 / 274｜RE075
- ZoteroKey: Q7BTGAGP
- 相关性等级: D
- 发表年份: 2006
- 作者: Hsu, K.H.; Ferreira, P.M.; Fang, N.
- 标题: Direct nanopatterning with solid ionic stamping
- 期刊: 
- DOI: 10.1115/IMECE2006-13441
- 摘要: Among the subtractive fabrication techniques nanoimprint lithography followed by metal etching processes3,4,5 provides features with size down to tens of nanometers6,7. With the aid of high strength tool, the resolution of electrochemical machining (ECM) has been pushed to sub-hundred nanometer regime4. As much as the high resolution it is capable of, nanoimprint lithography followed by metal etching processes bears the multi-step, complex lithography processes that require stringent process environment control and high-cost equipments. Similarly, the pattern dimension fidelity and pattern geometry of the transferred feature is limited by the current density distribution in the liquid-state electrolyte and its physical properties. Effort has been on developing patterning techniques and logic devices that are based on the ionic mass transport property in solid electrolytes. A quantized conductance atomic switch that operates at 1MHz with 0.6V of driving potential has been developed wherein silver mobile atoms bridges and opens the tunneling gap between Pt and silver sulfide wires when driven by a gate potential8. Nanopatterning techniques utilizing local metal cluster deposition and dissolution have also been developed to achieve sub-hundred nanometer line writing and dot deposition with scanning probe microscopy9,10,11. Here we present a novel solid state ionic subtractive stamping technique which provides nanoscale patterning of metallic features with high resolution. Developed based upon a single-step electrochemical material dissolution process in ambient conditions, this technique offers high throughput and high fidelity in metal pattern transfer at nanoscale, as well as the flexibility to be used for various kinds of metals and to be integrated with other nano-fabrication techniques for applications such as chemical sensors and photonic structures. Shown in Figure 1 is a model of ionic migration of silver species in a solid-state ionic conductor, silver sulfide. When subjected to an electric field applied across a silver-silver sulfide interface through anode and cathode attached to them respectively, in achieving the equilibrium of the electrochemical potential of silver atoms in the silver substrate and that in silver sulfide, silver atoms in the substrate oxidize into mobile ions and electrons. These mobilized silver ions then move freely from the interface through the conduction channels in the silver sulfide bulk towards the cathode. Upon receiving electrons when reaching cathode, silver ions reduce back to atoms and deposit on the interface between the cathode and Ag<inf>2</inf>S. The oxidation at the interface between anode and Ag <inf>2</inf>S is an ideal tool for surface micromachining in that mass transport only occurs at the portion of the surfaces of anode where actual physical contact exists, making it an ideal tool for pattern transfer. In our preliminary experiments, silver sulfide and silver substrate were chosen and stamping apparatus was built to perform solid state ionic subtractive stamping. Stamping was performed with the chronoamperometry operation mode of the Potentiostat for chosen potentials. Stampings were also run with a fixed potential of 0.3V but different lengths of time for stamping rate analysis. Shown in figure 2 are the SEM images of the silver sulfide stamp and the produced silver feature. The lateral resolution achieved is 120nm for line width. Shown in figure 3 are the stamping depths measured at different time steps of a stamping process and the calculated stamping rates at different time steps. The silver removal rate throughout the stamping process is found to remain the same. The constant stamping rate suggests constant ionic conduction which means constant ionic conductivity-the ionic conductivity of silver sulfide remains constant irrespective of silver concentration change, or the composition of the silver sulfide stamp. This is in good agreement with Hebb and Wagner12,13 in their electrochemical measurements of silver sulfide which states that ionic conductivity of silver sulfide is almost independent of composition, given the structure of ß-form silver sulfide is quite open and the considerable freedom in the disposition of silver ions. The rough surface of the generated features seen in figure 2 is thought to be due to the small depth of the pattern on the silver sulfide stamp which causes undesirable etch of silver and pulling of silver grains; the characterization and optimization of it is currently being investigated. To conclude, we have demonstrated a unique technique to pattern metal with sub-micron resolution in a high-throughput stamping process. The process is a solid-state, room temperature process that is highly compatible with a large variety of process technologies. In our initial attempt, a lateral resolution of 120nm is achieved. Copyright © 2006 by ASME.

### 总序号 76 / 274｜RE076
- ZoteroKey: FLQWZ26D
- 相关性等级: B
- 发表年份: 2023
- 作者: Hu, T.; Tian, J.; Dai, F.; Wang, X.; Wen, R.; Xu, S.
- 标题: Impact of the local environment on Li ion transport in inorganic components of solid electrolyte interphases
- 期刊: Journal of the American Chemical Society
- DOI: 10.1021/jacs.2c11521
- 摘要: The spontaneously formed passivation layer, the solid electrolyte interphase (SEI) between the electrode and electrolyte, is crucial to the performance and durability of Li ion batteries. However, the Li ion transport mechanism in the major inorganic components of the SEI (Li<inf>2</inf>CO<inf>3</inf> and LiF) is still unclear. Particularly, whether introducing an amorphous environment is beneficial for improving the Li ion diffusivity is under debate. Here, we investigate the Li ion diffusion mechanism in amorphous LiF and Li<inf>2</inf>CO<inf>3</inf> via machine-learning-potential-assisted molecular dynamics simulations. Our results show that the Li ion diffusivity in LiF at room temperature cannot be accurately captured by the Arrhenius extrapolation from the high temperature (>600 K) diffusivities (difference of ∼2 orders of magnitude). We reveal that the spontaneous formation of Li-F regular tetrahedrons at low temperatures (<500 K) leads to an extremely low Li ion diffusivity, suggesting that designing an amorphous bulk LiF-based SEI cannot help with the Li ion transport. We further show the critical role of Li<inf>2</inf>CO<inf>3</inf> in suppressing the Li-F regular tetrahedron formation when these two components of SEIs are mixed. Overall, our work provides atomic insights into the impact of the local environment on Li ion diffusion in the major SEI components and suggests that suppressing the formation of large-sized bulk-phase LiF might be critical to improve battery performance. © 2022 American Chemical Society.

### 总序号 77 / 274｜RE077
- ZoteroKey: USEQVN5K
- 相关性等级: A
- 发表年份: 2024
- 作者: Hu, T.; Xu, L.; Dai, F.; Zhou, G.; Fu, F.; Wang, X.; Li, L.; Ai, X.; Xu, S.
- 标题: Impact of amorphous LiF coating layers on cathode-electrolyte interfaces in solid-state batteries
- 期刊: Advanced Functional Materials
- DOI: 10.1002/adfm.202402993
- 摘要: High interfacial resistance between electrodes and solid-state electrolyte is the major cause for the failure of all-solid-state Li-ion batteries. Spontaneous (electro)chemical reactions and poor Li-ion diffusion at the interfaces are closely related to this increased impedance. Although introducing a coating layer can mitigate interfacial reactions and structural reconstruction, it may also lead to poor Li-ion diffusion. Balancing this trade-off therefore is crucial for the design of coating layer materials. In this study, the impact of the amorphous LiF (a-LiF) coating layer on interfacial structural reconstruction and Li-ion diffusion at the LiCoO<inf>2</inf>/Li<inf>6</inf>PS<inf>5</inf>Cl solid-state interface is explicitly elucidated via machine-learning-assisted molecular dynamics (MD) simulations. It is found that the a-LiF can effectively protect the P-S tetrahedron local structures in Li<inf>6</inf>PS<inf>5</inf>Cl but cannot suppress the formation of side product S<inf>2</inf> dimers. It is further discovered that once the a-LiF coating exceeds a certain critical thickness, emergence of ordered local structures will inhibit Li-ion diffusion. The simulations propose that the optimal thickness of the coating layer is around 1 nm. Overall, the work provides a microscopic understanding for effects of the a-LiF coating layer on the structural and kinetic properties of cathode-solid electrolyte interfaces and can guide the design of interfacial coating materials for solid-state batteries. © 2024 Wiley-VCH GmbH.

### 总序号 78 / 274｜RE078
- ZoteroKey: AGFWZ8SY
- 相关性等级: A
- 发表年份: 2024
- 作者: Huang, P.; Guo, Z.-S.
- 标题: Framework for electrochemical-mechanical behavior of all-solid-state batteries: from the reconstruction method to multi-physics and multi-scale modeling
- 期刊: International Journal of Solids and Structures
- DOI: 10.1016/j.ijsolstr.2024.113078
- 摘要: All-solid-state batteries (ASSBs) are high-energy, high-power batteries. To enhance the understanding of the electrochemical-mechanical behavior in ASSBs across different scales, we developed a multi-physics and multi-scale modeling framework. This framework incorporates elastoplastic finite deformation and electrode microstructures of ASSBs, and the role of gradient plasticity in the governing equation for multiple physical fields was discussed. Utilizing X-ray computed tomography, we reconstructed the microstructure through a machine learning (ML)-informed image segmentation process. Our study clarifies the impact of electrode microstructures on concentration, stress, voltage, delamination and buckling from AM to electrode scale. Comparative analysis of the Feret diameter distribution of active materials (AMs) shows that ML-informed image segmentation outperforms two traditional segmentation methods. We observed that the asynchronous diffusion saturation of AMs, varying in shape and size, significantly influences the electrochemical-mechanical behavior of ASSBs, resulting in complicated debonding indices and J-integral distribution at the interface. The proposed upscaling homogenization procedure is demonstrated to be efficient for buckling analysis, with the shape mode closely matching existing experimental observations. These results shed light on the critical multi-physics and multi-scale coupling mechanisms in ASSBs. © 2024 Elsevier Ltd

### 总序号 79 / 274｜RE079
- ZoteroKey: RHPARUYT
- 相关性等级: A
- 发表年份: 2025
- 作者: Huang, P.; Yang, Z.; Liu, Y.; Yu, P.; Liu, B.; Xu, M.; Avdeev, M.; Shi, S.
- 标题: A database of composition-processing-performance parameters for over 400 inorganic-polymer composite solid-state electrolytes
- 期刊: Advanced Theory and Simulations
- DOI: 10.1002/adts.202501125
- 摘要: Inorganic-polymer composite solid-state electrolytes (IPCSEs), which combine the advantages of inorganic fillers and polymer matrices, have emerged as promising candidates for all-solid-state batteries. However, achieving high ionic conductivity at room-temperature remains challenging due to interfacial phase effects, percolation-threshold limitations, and processing-induced structural defects. Moreover, the fragmentation and heterogeneity of existing literature data complicates systematic optimization, necessitating a unified database for data-driven discovery. Here, a comprehensive and traceable database is constructed by extracting and consolidating data from peer-reviewed literature, encompassing material compositions, processing conditions, and electrolyte performance for over 400 IPCSEs. Through Pearson correlation analysis, which quantifies a linear relationship between variables, key factors influencing ionic conductivity are identified, including filler type, content, and morphology. To validate the database's utility, a machine-learning-ready dataset is constructed and tassorted predictive models are trained. Experimental results show that the ionic conductivity prediction performance of support vector regression reaches an R2 of 0.90, demonstrating high-quality of the dataset and the promising utility for design optimization and quantitative assessment of composition-processing-performance relationships. This work not only offers a structural database for artificial-intelligence-driven electrolyte development but also translates data-driven insights into practical tools for advancing solid-state battery materials. © 2025 Wiley-VCH GmbH.

### 总序号 80 / 274｜RE080
- ZoteroKey: 6XVSQBD3
- 相关性等级: A
- 发表年份: 2025
- 作者: Huang, Y.; Chen, S.; Yu, X.; Zhou, J.; Su, C.; Fu, Y.; Guo, Y.; Bo, S.-H.; Zhu, H.
- 标题: Revealing the optimal cycling intervals and atomic-scale mechanisms of alkaline alloy anodes for solid-state batteries
- 期刊: Nano Energy
- DOI: 10.1016/j.nanoen.2025.111227
- 摘要: Alkaline alloy anodes present a promising alternative to pure Li or Na anodes for solid-state batteries. However, identifying optimal cycling intervals (e.g., Li<inf>x</inf>Al → Li<inf>y</inf>Al) and atomic-scale mechanisms for driving multi-performance synergy remains challenging. This study employed high-throughput calculations and machine learning to screen Li/Na alloys, focusing on dendrite free and high reversibility. The cycling intervals for alloys (Li-Al, Li-Ga, and Li-In) containing Group 13 elements are cycled in the Li/Na-poor region, those for alloys (Li-Si, Li-Ge, and Na-Sn) containing Group 14 elements in the Li/Na-moderate region, and for alloys (Li-Mg) containing Group 2 element in the Li/Na-rich region. Through machine learning analysis, the atomic-scale mechanisms for achieving multi-performance synergy are a decrease in BCM (Bader charge of alloying element M) for Li alloys and an increase in VPA (volume per atom) for Na alloys. Experimental validation confirms that LiAl is optimal phase for Li-Al alloy, with the best cycling interval in the Li/Na-poor region, both aligning with computational results. These findings highlight the optimization of cycling intervals and atomic-scale mechanisms for improved Li/Na alloy performance, providing valuable guidance for their application in commercial solid-state batteries. © 2025 Elsevier Ltd

### 总序号 81 / 274｜RE081
- ZoteroKey: JT8ZWAG5
- 相关性等级: D
- 发表年份: 2025
- 作者: Hudson, B.G.; Bjorklund, J.L.; Mena Santiago, N.C.; Qu, X.; Santana, J.A.; Mason, S.E.
- 标题: Fundamental insights into cathode stability: linking compositional tuning and local coordination in complex metal oxides under aqueous transformations
- 期刊: Journal of Physical Chemistry C
- DOI: 10.1021/acs.jpcc.5c02972
- 摘要: Compositional tuning of complex metal oxides in Li-ion battery materials influences their performance as well as their end-of-life behavior, in particular, the tendency to release toxic metal cations in aqueous solution. We modeled ternary variants of a parent LiCoO<inf>2</inf>delafossite structure by varying the metal identity and relative amounts. This yielded ten model formulations of Li(A<inf>4/6</inf>B<inf>1/6</inf>C<inf>1/6</inf>)O<inf>2</inf>, where the material is enriched with the A metal and doped with B and C, with Ni, Mn, Co, Fe, Al, V, and Ti as constituent metals. To assess their stability in aqueous conditions, metal release energetics were calculated using a combination of Density Functional Theory calculations and thermodynamics. Metal release in ternary oxides is dictated by subtle variations in the coordination environment of the leaving group. To identify governing chemical features across diverse compositions with varying local coordination environments, we leverage random forest regression and descriptor importance analysis. A key result is that metal–oxygen orbital hybridization, quantified using a projected density-of-states-derived descriptor, H<inf>d/p</inf>, provides a physically grounded measure of interaction strength that governs metal release energetics. This refined perspective goes beyond conventional oxidation state considerations and offers more robust insights for materials science. Finally, we model defect surface-bound O<inf>2</inf>dimer formation as a proxy for reactive oxygen species (ROS) generation. The results show that Ni-rich compositions more readily stabilize spin-polarized O<inf>2</inf>dimers, corroborating experimental reports of an increased ROS-driven biological response. Our results establish a compositional and electronic basis for metal release and surface oxygen reactivity that form a rationale for complex metal oxide design principles. © 2025 American Chemical Society

### 总序号 82 / 274｜RE082
- ZoteroKey: GYRKTC6Q
- 相关性等级: D
- 发表年份: 2024
- 作者: Hulede, I.E.L.; Dwivedi, M.; Venegas, O.; Enayati, S.; Shunmugam, A.S.; Mukherjee, A.
- 标题: Demonstration of person presence detection using 5G synchronization signals on SDR testbed
- 期刊: 
- DOI: 10.1109/MILCOM61039.2024.10773810
- 摘要: The rapid evolution of wireless communications in the Fifth Generation (5G) has seen many practical use cases. One important use case, which is a potential candidate for the Sixth Generation (6G) is sensing and tracking and this holds much promise in the development of Integrated Sensing and Communications (ISAC). This paper focuses on the utilization of the 5G synchronization signal blocks (SSBs) which are emitted periodically to perform detection. Our post-processing involves extracting Channel State Information (CSI) estimates from the In-phase / Quadrature (IQ) samples collected over the air interface from a 5G Base Station (BS) to a User Equipment (UE) and use this data as input into a deep learning model to perform person presence detection. This demonstration provides a complete pipeline showcasing data collection, post-processing, model classification and visualization for person detection. Detection can be achieved for other objects such ground or aerial vehicles etc. but this paper will be focused on person detection. © 2024 IEEE.

### 总序号 83 / 274｜RE083
- ZoteroKey: TD36JYBQ
- 相关性等级: B
- 发表年份: 2025
- 作者: Hussain, S.J.; Liu, T.; Raza, R.; Sun, Q.
- 标题: Theoretical design of high-performance solid-state electrolyte Na3La3Gd1Sm1Cl18
- 期刊: ACS Applied Energy Materials
- DOI: 10.1021/acsaem.5c00529
- 摘要: Leveraging density functional theory, deep potential model, and grand potential phase diagram analysis, we have developed a promising solid-state electrolyte based on sodium chloride, Na<inf>3</inf>La<inf>3</inf>GdSmCl<inf>18</inf> (NLGSC). This material demonstrates outstanding stability in thermal, dynamical, mechanical, and thermodynamic aspects, complemented by a wide band gap of 5.6 eV and excellent ductility with a Pugh’s ratio of 2.30. Importantly, NLGSC achieves a high ionic conductivity of 3.00 mS/cm at 300 K, a low activation energy of 0.24 eV, and a migration barrier of only 0.20 eV along the crystallographic c-axis. Furthermore, it displays a broad electrochemical stability window spanning 0.65 to 3.78 V and superior chemical compatibility with high-voltage cathode materials such as Na<inf>2</inf>FePO<inf>4</inf>F, Na<inf>3</inf>V<inf>2</inf>(PO<inf>4</inf>)<inf>3</inf>, and Na<inf>3</inf>V<inf>2</inf>P<inf>2</inf>O<inf>8</inf>F<inf>3</inf>. These findings establish NLGSC as a promising solid-state electrolyte for Na-ion batteries, further expanding the applications of the recently synthesized chloride superionic conductors [Nature 2023, 616, and 77]. © 2025 American Chemical Society.

### 总序号 84 / 274｜RE084
- ZoteroKey: 782FG64Z
- 相关性等级: A
- 发表年份: 2024
- 作者: Iwasaki, R.; Tanibata, N.; Takeda, H.; Nakayama, M.
- 标题: Universal-neural-network-potential molecular dynamics for lithium metal and garnet-type solid electrolyte interface
- 期刊: Communications Materials
- DOI: 10.1038/s43246-024-00595-0
- 摘要: All-solid-state Li-metal batteries can conceivably improve the safety and extend the driving ranges of electric vehicles. In this regard, the garnet-type solid electrolyte Li<inf>7</inf>La<inf>3</inf>Zr<inf>2</inf>O<inf>12</inf> (LLZ) has garnered considerable attention because of its high Li-ion conductivity and nonreactivity towards molten Li metal. Here, we perform molecular dynamics (MD) simulations using a universal neural network potential (UNNP) to analyse the Li-ion exchange at the LLZ/Li interface at the atomic scale. The UNNP-MD calculations show that Li ions traverse the LLZ/Li interface and that excess Li ions relative to the stoichiometric composition accumulate in an approximately 1 nm-thick zone near the LLZ phase interface, signifying the formation of a space-charge layer. Electronic structural analysis of the UNNP-MD-derived configuration, performed using density functional theory calculations, reveals band bending near the LLZ phase interface and the simultaneous suppression of Li metal reduction. These findings can help expedite the development of rationally designed all-solid-state Li-metal batteries. © The Author(s) 2024.

### 总序号 85 / 274｜RE085
- ZoteroKey: MQY6ZZX2
- 相关性等级: C
- 发表年份: 2025
- 作者: Jadhav, P.; Deshmukh, S.
- 标题: Integrating AI and circular economy principles for sustainable electric vehicle battery management
- 期刊: 
- DOI: 10.1109/CMSS66566.2025.11182485
- 摘要: Electric vehicles (EVs) are increasingly being adopted as a green alternative to decarbonise the transport sector. Central to this revolution is the ongoing innovation in battery technologies, specifically the advanced electrode materials. This review discusses recent progress in cathode and anode materials such as high-nickel layered oxides (e.g., NMC 811), cobalt-free chemistries such as lithium iron phosphate (LFP), and high-capacity anodes such as silicon and lithium metal. The functions of composite and solid-state electrolytes are also investigated with respect to their assistance in increasing safety, energy density, and heat stability. Besides material advancements, the manuscript highlights novel manufacturing methods, including dry electrode formation and additive manufacturing, that enhance performance, scalability, and sustainability. Some of the primary challenges, like interface instability, dendrite growth, and low recyclability, are addressed along with the existing strategies to overcome these. Through the presentation of these advancements, the paper offers an innovative perspective on the future of EV battery design, highlighting the requirement for collaborative strategies combining material science, interface engineering, and scale-up manufacturing to deliver next-generation, high-performance energy storage systems. © 2025 IEEE.

### 总序号 86 / 274｜RE086
- ZoteroKey: Z364S3HI
- 相关性等级: A
- 发表年份: 2025
- 作者: Jalem, R.; Tateyama, Y.; Takada, K.; Yamada, T.; Teshima, K.
- 标题: First-principles study on the interfacial cathode-contact stability and Li diffusivity of N-doped Li6Zr2O7 for all-solid-state Li-ion batteries
- 期刊: Small Methods
- DOI: 10.1002/smtd.202501289
- 摘要: Here, N-doped Li<inf>6</inf>Zr<inf>2</inf>O<inf>7</inf> (LZON) is investigated using first-principles density functional theory (DFT) methods to evaluate its (electro)chemical stability and Li-ion transport properties for its novel design as a practical dual-use Li ionic conductor, both as a cathode-coating layer (CCL) and solid electrolyte (SE) in all-solid-state Li-ion batteries (ASSBs). Thermodynamic free energy calculations showed that LZO, as CCL and SE, is chemically stable versus most known cathode materials. Focusing on LiCoO<inf>2</inf> (LCO) cathode, explicit hetero-interface modeling analysis of the low-energy LCO(104)|LZO(001) interface revealed that LZO can form a strongly adhered and a low-strain contact with LCO. The electronic structure of this interface has LCO-side states (Co-3d, O-2p) occupying the highest occupied states, thereby facilitating a stable cell charging. Climbing-image nudged elastic band calculations results suggested that the LCO(104)|LZO(001) interface also has interface-normal diffusion pathways with low Li ion migration energy. Meanwhile, ab-initio- and machine-learning-based molecular dynamics simulation results confirmed that Li diffusivity in bulk LZO can be greatly enhanced by several orders of magnitude via aliovalent N-doping with Li interstitial addition. For the LCO(104)|LZON(001) interface, the N dopant is determined to energetically prefer the LZON bulk region, the corresponding interface electronic structure that can also facilitate a stable ASSB cell charging. © 2025 The Author(s). Small Methods published by Wiley-VCH GmbH.

### 总序号 87 / 274｜RE087
- ZoteroKey: V32XJETB
- 相关性等级: B
- 发表年份: 2025
- 作者: Jeon, D.W.; Choi, W.; Kang, J.H.; Kim, H.W.; Kang, M.S.; Kim, W.; Lee, H.U.; Ko, H.; Joohyun Kim, P.J.; Cho, S.B.
- 标题: Rational material design of chemically inert oxide anode coating layers for lithium metal and all-solid-state batteries
- 期刊: Applied Surface Science Advances
- DOI: 10.1016/j.apsadv.2025.100842
- 摘要: While many coating materials have been explored to address the compatibility issues between Li anodes and solid-state electrolytes, a fully tailored material has yet to be suggested. Herein, we systematically evaluated potential coating candidate material properties to establish effective guidelines for functional battery material discovery. By performing high-throughput screening with various methodologies, we identified promising coating candidates such as LiTbO<inf>2</inf>, and LiDyO<inf>2</inf>, which exhibit inhibition of Li dendrite growth, non-reactivity, lithiophilicity, and sufficient ionic conductivity. Additionally, instead of directly synthesizing the coating layer from commercialized binary precursors, we experimentally induced the coating layers LiTbO<inf>2</inf> and LiDyO<inf>2</inf> from the binaries within the cell and validated their potential as coatings. Our findings provide a systematic framework for discovering and developing new materials to enhance the performance, safety, and commercial viability of all solid-state batteries. © 2025 The Author(s)

### 总序号 88 / 274｜RE088
- ZoteroKey: PP8WYHZ7
- 相关性等级: C
- 发表年份: 2022
- 作者: Johari, N.S.M.; Jonderian, A.; Jia, S.; Cozea, V.; Yao, E.; Adnan, S.B.R.S.; Ahmad, N.; McCalla, E.
- 标题: High-throughput development of Na2ZnSiO4-based hybrid electrolytes for sodium-ion batteries
- 期刊: Journal of Power Sources
- DOI: 10.1016/j.jpowsour.2022.231706
- 摘要: All-solid sodium-ion batteries are a very attractive technology for large scale applications such as grid storage. Herein, a hybrid solid-state electrolyte (HybSSE) made of halloysite clay-derived Na<inf>2</inf>ZnSiO<inf>4</inf> ceramic and ionic liquid is developed by way of high-throughput methods. This involved making over 700 ceramics in order to both optimize the synthesis and screen 22 different substituents at 8 different substitution levels. This work yielded HybSSE with ionic conductivities as high as 0.453 mS cm−1 at room temperature and 2.27 mS cm−1 at 48 °C. This is an important improvement by a factor of nearly 20 over those reported previously. The improved ionic conductivities now make this HybSSE a viable candidate for quasi-solid Na-ion batteries. Further screening of electronic conductivity shows that dendrite growth within all tested HybSSEs is not expected to be a concern, nor is electrochemical instability on the cathode side. By contrast, all HybSSEs are found to be unstable against sodium metal, with the lowest decomposition potential being 0.8 V vs. Na. Thus, sodium metal anodes are not feasible here without the use of a buffering layer. The results therefore represent important improvements in this class of electrolytes and also guide future research and development. © 2022 Elsevier B.V.

### 总序号 89 / 274｜RE089
- ZoteroKey: 9TRBI3FU
- 相关性等级: C
- 发表年份: 2022
- 作者: Jonderian, A.; Anderson, E.; Peng, R.; Xu, P.; Xia, S.; Cozea, V.; McCalla, E.
- 标题: Suite of high-throughput experiments for screening solid electrolytes for Li batteries
- 期刊: Journal of the Electrochemical Society
- DOI: 10.1149/1945-7111/ac6a15
- 摘要: All-solid lithium batteries are an important technology to achieve safer batteries with potentially longer life. Efforts over the past decade have generated a vast list of candidate solid electrolytes. High-throughput methods have already been useful in this context, but studies have been limited to room temperature ionic conductivities. Although a high ionic conductivity is necessary, this single property is insufficient to ensure function in a solid battery. Herein, a suite of high-throughput methods is introduced where 64 samples are synthesized simultaneously. Herein, we demonstrate for the first time the high-throughput capability of obtaining: (1) ionic conductivities at and above room temperature to extract activation energies, (2) electronic conductivities to evaluate the risk of dendrite growth within the electrolytes, (3) electrochemical stability window, and (4) chemical stability against lithium. Importantly, the stability window is obtained by testing the electrolyte in a composite electrode with conductive carbon, thereby avoiding the overestimations of stability that are rampant in the literature. Each method was validated using two reference materials chosen as they show high contrast for all properties. The results systematically show excellent reproducibility and good agreement with the literature. This suite of techniques provides meaningful properties necessary to evaluate candidate solid electrolytes. © 2022 Electrochemical Society Inc.. All rights reserved.

### 总序号 90 / 274｜RE090
- ZoteroKey: N4HTQVSK
- 相关性等级: A
- 发表年份: 2024
- 作者: Jun, K.; Xiao, Y.; Sun, W.; Byeon, Y.-W.; Kim, H.; Ceder, G.
- 标题: Nitride lithium-ion conductors with enhanced oxidative stability
- 期刊: Journal of the Electrochemical Society
- DOI: 10.1149/1945-7111/ad76db
- 摘要: It is desirable to develop solid electrolytes that have both excellent reductive stability against lithium metal and oxidative stability against high-voltage cathodes. However, no inorganic superionic conductors reported thus far satisfy these criteria. Nitrides exhibit intrinsically superior stability against reduction but are often readily oxidized at voltages as low as 0.6 V. In this article, we investigated all nitride-based compounds to search for materials with improved oxidative stabilities over 2.0 V while retaining their intrinsic stability against Li metal. We found two compounds, LiPN<inf>2</inf> and Li<inf>2</inf>CN<inf>2</inf>, with high oxidative stability > 2.0 V and low vacancy migration energies. Using fine-tuned CHGNet machine-learning interatomic potential, we found that upon introducing aliovalent dopants to introduce vacancies in Li<inf>2</inf>CN<inf>2</inf>, the dopant and vacancy strongly anchor with each other to result in trapped vacancies, which lowers ionic conductivity. In contrast, vacancies and dopants have minimal interactions in LiPN<inf>2</inf>, resulting in a high ionic conductivity. These two compounds were synthesized, but their ionic conductivities were not successfully measured because of the challenges in densification. With improved processing conditions, these compounds may serve as anode-side separators in dual-separator-type all-solid-state batteries or anode buffer layer materials interfaced with lithium metal. © 2024 The Author(s). Published on behalf of The Electrochemical Society by IOP Publishing Limited

### 总序号 91 / 274｜RE091
- ZoteroKey: 2ZPEI9AD
- 相关性等级: A
- 发表年份: 2020
- 作者: Kahle, L.; Marcolongo, A.; Marzari, N.
- 标题: High-throughput computational screening for solid-state Li-ion conductors
- 期刊: Energy & Environmental Science
- DOI: 10.1039/c9ee02457c
- 摘要: We present a computational screening of experimental structural repositories for fast Li-ion conductors, with the goal of finding new candidate materials for application as solid-state electrolytes in next-generation batteries. We start from ∼1400 unique Li-containing materials, of which ∼900 are insulators at the level of density-functional theory. For those, we calculate the diffusion coefficient in a highly automated fashion, using extensive molecular dynamics simulations on a potential energy surface (the recently published pinball model) fitted on first-principles forces. The ∼130 most promising candidates are studied with full first-principles molecular dynamics, including an estimate of the activation barrier for the most diffusive structures. The results of the first-principles simulations of the candidate solid-state electrolytes found are discussed in detail. © 2020 The Royal Society of Chemistry.

### 总序号 92 / 274｜RE092
- ZoteroKey: 5XRKZPNP
- 相关性等级: A
- 发表年份: 2023
- 作者: Kang, S.; Kim, M.; Min, K.
- 标题: Discovery of superionic solid-state electrolyte for Li-ion batteries via machine learning
- 期刊: Journal of Physical Chemistry C
- DOI: 10.1021/acs.jpcc.3c02908
- 摘要: Li-ion solid-state electrolytes (Li-SSEs) hold promise to solve critical issues related to conventional Li-ion batteries (LIBs), such as the flammability of liquid electrolytes and dendrite growth. In this study, we develop a platform involving a high-throughput screening process and machine learning surrogate model for identifying superionic Li-SSEs among 19,480 Li-containing materials. Li-SSE candidates are selected based on the screening criteria, and their ionic conductivities are predicted. For the training database, the ionic conductivities and crystal systems of various inorganic SSEs, such as Na SuperIonic CONductor (NASICON), argyrodite, and halide, are obtained from previous literature. Subsequently, a chemical descriptor (CD), crystal system, and number of atoms are used as machine-readable features. To reduce the uncertainty in the surrogate model, the ensemble method, which considers the two best-performing models, is employed; the mean prediction accuracies are found to be 0.887 and 0.886, respectively. Furthermore, first-principles calculations are conducted to confirm the ionic conductivities of the strong candidates. Finally, three potential superionic Li-SSEs that have not been previously investigated are proposed. We believe that the platform constructed and explored in this work can accelerate the search for Li-SSEs with satisfactory performance at a minimum cost. © 2023 American Chemical Society.

### 总序号 93 / 274｜RE093
- ZoteroKey: NRMG658E
- 相关性等级: D
- 发表年份: 2023
- 作者: Kang, T.; Chen, Y.; Lin, G.; Jin, S.; Li, L.; Sun, H.; Hu, S.; Wu, W.
- 标题: Metal ion recognition sensor based on resistive switching effect
- 期刊: 
- DOI: 10.1109/MEMS49605.2023.10052388
- 摘要: This paper reports a novel metal ion sensor composed of sandwiched Electrolyte-Oxide-Metal (EOM) structure. The EOM devices exhibit obvious resistive switching characteristics when excited by voltage. We test four electrolytes under different SiO2 thicknesses and different electrolyte concentrations to research the resistive switching characteristics of the devices. The experiments show that the silicon oxide films fabricated by Plasma Enhanced Chemical Vapor Deposition can have relatively uniform turn-on voltage characteristics. In addition, we did more than 3000 tests for each electrolyte at 0.1M concentration and made a data set. A Deep Neural Network is constructed to train this data set, and the recognition accuracy reaches 99.6%. This demonstrates the potential of EOM devices in the field of identifying multiple metal ions. © 2023 IEEE.

### 总序号 94 / 274｜RE094
- ZoteroKey: IKIEQADH
- 相关性等级: C
- 发表年份: 2024
- 作者: Kazyak, E.; Garcia-Mendez, R.
- 标题: Recent progress and challenges for manufacturing and operating solid-state batteries for electric vehicles
- 期刊: MRS Bulletin
- DOI: 10.1557/s43577-024-00740-7
- 摘要: Solid-state batteries (SSBs) are expected to play an important role in vehicle electrification within the next decade. Recent advances in materials, interfacial design, and manufacturing have rapidly advanced SSB technologies toward commercialization. Many of these advances have been made possible in part by advanced characterization methods, which elucidated materials properties, interfacial behaviors, and degradation modes and their underlying causes. These insights have informed efforts to advance manufacturing and synthesis approaches and achieve improved performance. To reach widespread adoption, challenges associated with rate capability, reducing or eliminating the need for stack pressure, and high-throughput manufacturing must be addressed. This article summarizes recent progress, current understanding, ongoing challenges, and future needs to accelerate the development of next-generation, high-performance SSBs for electric vehicle applications. In doing so, the importance of scalable and sustainable processing of battery components is emphasized as critical to the maturation and commercial success of SSB technology. Graphical abstract: (Figure presented.). © The Author(s), under exclusive License to the Materials Research Society 2024.

### 总序号 95 / 274｜RE095
- ZoteroKey: VPU4HQ4X
- 相关性等级: D
- 发表年份: 2024
- 作者: Kim, H.; Epting, W.K.; Abernathy, H.W.; Rollett, A.D.; Salvador, P.A.
- 标题: Advantages of ionic conductors over electronic conductors as infiltrates in solid oxide fuel cell cathodes
- 期刊: International Journal of Hydrogen Energy
- DOI: 10.1016/j.ijhydene.2024.02.029
- 摘要: To investigate the difference between ionic and electronic conductors as infiltrates in solid oxide fuel cells (SOFCs), high-throughput and high-performance finite element simulations were carried out on 51 different cathode microstructures. Five cathode backbones, reconstructed from a commercial SOFC, were infiltrated computationally with varying number densities of nanoscale electronically or ionically conducting particles. Local electrochemical quantities were computed within the volumetric meshes that represent the complex 3D microstructural morphologies that include the infiltrated particles. As infiltrates, ionic conductors improve the performance more than electronic conductors. By differentiating transport and reaction pathways originating from backbone phases and infiltrates, we show that new ionic transport pathways opened by the ionically conducting infiltrates are the origin of this difference. These new transport paths redistribute current throughout the cathode, thereby increasing (decreasing) the available local activation (Ohmic) overpotential at triple phase boundaries and rendering them more active than for the case of electronic conductors as infiltrates. These results give us insight to engineering improved electrodes for SOFCs via infiltration with surface active nano-particles. © 2024 The Authors

### 总序号 96 / 274｜RE096
- ZoteroKey: VW3BHLGF
- 相关性等级: A
- 发表年份: 2024
- 作者: Kim, J.H.; Jun, B.; Jang, Y.J.; Choi, S.H.; Choi, S.H.; Cho, S.M.; Kim, Y.-G.; Kim, B.-H.; Lee, S.U.
- 标题: Highly reliable and large-scale simulations of promising argyrodite solid-state electrolytes using a machine-learned moment tensor potential
- 期刊: Nano Energy
- DOI: 10.1016/j.nanoen.2024.109436
- 摘要: The high ionic conductivity of argyrodite makes it an attractive candidate for solid-state electrolytes (SSEs) in all-solid-state Li-ion batteries (ASSBs). Although great effort has been devoted to using ab initio molecular dynamics (AIMD) to evaluate ionic conductivity and elucidate the Li-ion diffusion mechanism of argyrodite-based SSEs, limitations in system size, simulation temperatures, and time associated with AIMD make accurate predictions and analysis of Li-ion diffusion challenging. Here, we present a reliable, large-scale computational approach to realistic simulation of SSEs in the bulk and at the grain boundary (GB) based on moment tensor potentials (MTPs) trained at the van der Waals optB88 level of theory. MTPs enable sufficiently large-scale and long-time simulations that reflect all possible configurational disorder of experimental crystal structures and provide accurate ionic conductivities that are close to values measured experimentally in halogenated Li-argyrodite (Li<inf>6</inf>PS<inf>5</inf>X [X = Cl, Br, I]). Our simulations show that the vibrational motion of a PS<inf>4</inf> polyhedron has a positive effect on ionic conductivity. We also developed an accurate MTP using an active-learning approach to exploring Li-ion diffusion at the GB in polycrystalline SSEs. Simulations of the molecular dynamics of large ∑5100021 (>10,000-atom) GB models reveal that Li-ion accumulation around the GB region retards ionic conductivity and extends into an interior region approximately 20 Å from the GB interface. This work provides a practical approach to realistic large-scale and interfacial GB simulations that are otherwise inaccessible through ab initio calculations by developing accurate machine-learned MTPs. © 2024 Elsevier Ltd

### 总序号 97 / 274｜RE097
- ZoteroKey: GDX7Z5RH
- 相关性等级: A
- 发表年份: 2025
- 作者: Kim, J.-H.; Sun, J.; Kim, J.; Hong, J.-M.; Kang, S.; Jeong, J.; Kim, E.; Park, D.-H.; Jang, J.-S.; Lim, J.-W.; Lee, G.-I.; Min, K.; Park, K.-W.
- 标题: Machine learning-driven discovery of innovative hybrid solid electrolytes for high-performance all-solid-state batteries
- 期刊: Chemical Engineering Journal
- DOI: 10.1016/j.cej.2025.161926
- 摘要: Research has actively focused on polymer/oxide-based hybrid solid electrolytes (HSEs) for next-generation all-solid-state batteries (ASSBs) with high energy densities and excellent safety. To accelerate the commercialization of ASSBs to replace existing lithium-ion batteries (LIBs), new HSE materials with excellent ionic conductivity, electrochemical stability, and the ability to suppress lithium dendrite growth, must be developed. In this study, 61 candidates from 10,368 dual-doped Li<inf>7</inf>La<inf>3</inf>Zr<inf>2</inf>O<inf>12</inf> (LLZO) compositions were screened using machine learning (ML) and density functional theory, to satisfy the fundamental criteria for solid-state electrolytes (SSEs), including a bandgap (E<inf>g</inf>), energy above the convex hull (E<inf>hull</inf>), ionic conductivity, and elastic properties. Among these, five promising dual-doped LLZO candidates are used as fillers to create poly(vinylidene fluoride-co-hexafluoropropylene) (PVDF-HFP)-based HSEs, that demonstrated a superior electrochemical performance compared with that of bare HSEs made with undoped LLZO fillers. Notably, Zn 0.25 and Ti 0.25 mol dual-doped LLZO (Zn-Ti HSE), used as a filler, exhibited the best electrochemical performances with an ionic conductivity of 8.7 × 10−4 S cm−1 at 25 °C and electrochemical stability of ∼4.8 V at 55 °C. Furthermore, LiFePO<inf>4</inf>/HSE/Li ASSBs incorporating the two best-performing Zn-Ti HSE demonstrated a superior initial specific capacity (ISC: 167 mAh g−1 at 0.2C), cycling performance (retention: 91 % at 100 cycles), and rate capability (160 mAh g−1 at 1.0C) compared with those of the bare HSE (ISC: 120 mAh g−1, retention: 82 %, and 55 mAh g−1 at 0.2C). Our findings suggest that an ML-based screening combined with experimental characterization can accelerate the finding of promising SSE materials. © 2025 Elsevier B.V.

### 总序号 98 / 274｜RE098
- ZoteroKey: C5RKRJZR
- 相关性等级: A
- 发表年份: 2024
- 作者: Kim, K.; Adelstein, N.; Dive, A.; Grieder, A.; Kang, S.; Wood, B.C.; Wan, L.F.
- 标题: Probing degradation at solid-state battery interfaces using machine-learning interatomic potential
- 期刊: Energy Storage Materials
- DOI: 10.1016/j.ensm.2024.103842
- 摘要: Solid-state batteries featuring fast ion-conducting solid electrolytes are promising next-generation energy storage technologies, yet challenges remain for practical deployment due to electro-chemo-mechanical instabilities at solid-solid interfaces. These interfaces, which include homogeneous/internal interfaces such as grain boundaries (GBs) and heterogeneous/external interfaces between solid-electrolyte and electrode materials, can impede Li-ion transport, deteriorate performance, and eventually lead to cell failure. Here we leverage large-scale molecular simulations, enabled by validated machine-learning interatomic potentials, to directly probe the onset of interfacial degradation at the garnet Li<inf>7</inf>La<inf>3</inf>Zr<inf>2</inf>O<inf>12</inf> (LLZO) solid-electrolyte/LiCoO<inf>2</inf> (LCO) cathode interface. By surveying different interfacial geometries and compositions, it is found that Li-deficient interfaces can lead to severe interfacial disordering with cation mixing and Co interdiffusion from LCO into LLZO. By contrast, Li-sufficient interfaces are less disordered, although elemental segregation with local ordering is observed. As a consequence of Co interdiffusion, Co-rich regions are formed at the GBs of LLZO due to cation segregation and trapping effects. This behavior is independent of the GB tilting axis, degree of disorder at the GBs, and Co concentration, which implies Co clustering at GBs is a general phenomenon in polycrystalline LLZO and can dictate its overall transport and mechanical properties. Our findings elucidate the underlying fundamental mechanisms that give rise to experimentally observed physicochemical properties and provide guidelines for interface design that can mitigate interfacial degradation and improve cycling performance. © 2024 Elsevier B.V.

### 总序号 99 / 274｜RE099
- ZoteroKey: CN29ZGH6
- 相关性等级: B
- 发表年份: 2022
- 作者: Kim, K.; Dive, A.; Grieder, A.; Adelstein, N.; Kang, S.; Wan, L.F.; Wood, B.C.
- 标题: Flexible machine-learning interatomic potential for simulating structural disordering behavior of Li7La3Zr2O12solid electrolytes
- 期刊: Journal of Chemical Physics
- DOI: 10.1063/5.0090341
- 摘要: Batteries based on solid-state electrolytes, including Li7La3Zr2O12 (LLZO), promise improved safety and increased energy density; however, atomic disorder at grain boundaries and phase boundaries can severely deteriorate their performance. Machine-learning (ML) interatomic potentials offer a uniquely compelling solution for simulating chemical processes, rare events, and phase transitions associated with these complex interfaces by mixing high scalability with quantum-level accuracy, provided that they can be trained to properly address atomic disorder. To this end, we report the construction and validation of an ML potential that is specifically designed to simulate crystalline, disordered, and amorphous LLZO systems across a wide range of conditions. The ML model is based on a neural network algorithm and is trained using ab initio data. Performance tests prove that the developed ML potential can predict accurate structural and vibrational characteristics, elastic properties, and Li diffusivity of LLZO comparable to ab initio simulations. As a demonstration of its applicability to larger systems, we show that the potential can correctly capture grain boundary effects on diffusivity, as well as the thermal transition behavior of LLZO. These examples show that the ML potential enables simulations of transitions between well-defined and disordered structures with quantum-level accuracy at speeds thousands of times faster than ab initio methods. © 2022 Author(s).

### 总序号 100 / 274｜RE100
- ZoteroKey: 9NAUDAX6
- 相关性等级: B
- 发表年份: 2025
- 作者: Kim, S.Y.; Kwon, S.W.; Bashir, M.; Lee, J.S.
- 标题: Predicting dendrite growth in lithium metal batteries through iterative neural networks and voltage embedding
- 期刊: npj Computational Materials
- DOI: 10.1038/s41524-025-01824-x
- 摘要: With lithium-ion energy density nearing its limits, next-generation storage requires an atomic-scale understanding of dendrites and the solid-electrolyte interphase evolution. Conventional simulations remain computationally prohibitive, whereas machine learning typically predicts macroscopic metrics rather than ion dynamics. We present a deep learning framework that couples a one-dimensional convolutional network with iterative training and a physics-based voltage embedding to forecast ion positions, charge distributions, and dendritic morphology over repeated charge and discharge cycles in lithium metal batteries. The model achieves a mean error of 1.53% for atomic positions and reduces computation time from 18 h (molecular dynamics simulation) to 25 min (proposed framework). It preserves redox trends across cycles and reproduces electrolyte-dependent dendrite suppression (Dice similarity coefficient 0.90; mean absolute percentage error < 2%). The approach offers a practical surrogate for time-series atomistic simulation and supports internal-state screening, failure diagnosis, and the design of next-generation systems. © The Author(s) 2025.

### 总序号 101 / 274｜RE101
- ZoteroKey: QETFTTAT
- 相关性等级: B
- 发表年份: 2022
- 作者: Kim, S.Y.; Li, J.
- 标题: Machine learning of metal-ceramic wettability
- 期刊: Journal of Materiomics
- DOI: 10.1016/j.jmat.2021.03.014
- 摘要: The adhesion and wetting between metal and ceramic is a basic problem in materials science and engineering. For example, past materials selection for metal-ceramic composites has relied on random trials and heuristics due to a limited understanding of their adhesion; the large chemical/structural variability that such interfaces can have hinders the identification of the governing factors. Here based on literature data, we have developed a database with ∼1,000 experimentally measured wetting angles at different temperatures and atmospheric conditions, and come up with a model for the wettability of ionocovalent ceramics (ICs) by metals using a machine learning (ML) algorithm. The random forest model uses the testing temperature and ∼40 features generated based on the chemical compositions of the metal and the ceramic as predictors and exhibits strong predictive power with an R2 of ∼0.86. Moreover, this model and the featurization code are integrated into a single computational pipeline to enable (1) predicting metal-IC wettability of interest and (2) high-throughput searching of ICs with the desired wettability by certain metals in the entire Inorganic Crystallographic Structure Database. As a demonstration of this pipeline, the wettability of a Li-ion and electron insulator (LEI), CaO, by molten Li is estimated and compared with ab initio molecular dynamics simulation result. This ML pipeline can serve as a practical tool for methodical design of materials in systems where certain metal-ceramic wettability is desired. © 2021 The Chinese Ceramic Society

### 总序号 102 / 274｜RE102
- ZoteroKey: L2BB36Y2
- 相关性等级: B
- 发表年份: 2024
- 作者: Kireeva, N.V.; Tsivadze, A.Y.
- 标题: Using machine learning towards enhancement of electrochemical activity in OER/ORR half-reactions of MXene cathode materials for Li-air batteries
- 期刊: Solid State Ionics
- DOI: 10.1016/j.ssi.2024.116742
- 摘要: Metal-air batteries are the target of the ever-growing interest as considering as the new “lead” technology among the most promising electrochemical energy storage solutions. The projected energy density of lithium-air batteries considered in this study exceeds current commercial lithium-ion batteries by more than three times. In this study, we consider the characteristics of MXenes, 2D layered phases with such attractive characteristics as a high specific surface area with the numerous active reaction centers, mechanical strength, the diverse functional characteristics and the perspectives of scalability of their production, which are of importance for the practical realization of Li-air batteries of different architecture. The formation of the phases of complex content and structure inherent to pseudomorphism at the interface, as it is actual for the objects of our study, allows one to conclude that it is necessary to consider the processes that occur at the interfaces of lithium-air battery cathodes in direct relation to the cathode material used. Machine learning methods were involved in model development for (i) MXenes predicting the electrochemical phase diagrams, Pourbaix diagrams, which circumscribe the stability window of MXenes of certain composition formed with synthesis-defined terminations as a function of pH and U<inf>SHE</inf> for single and double MXenes and (ii) the elastic characteristics of MAX phases, precursors of MXenes, to assess the commensurability of the interface of MXene cathode materials and Li<inf>2</inf>O<inf>2</inf> phase as well as the prospects of using target MXene compositions combined with the solid electrolyte materials of different families for employing in all-solid-state Li-air batteries. The obtained models demonstrate high predictive performance that argue on the possibility to use them for rational screening of new phases with desired functional characteristics. © 2024

### 总序号 103 / 274｜RE103
- ZoteroKey: W2PYYLRQ
- 相关性等级: A
- 发表年份: 2023
- 作者: Kireeva, N.V.; Tsivadze, A.Y.; Pervov, V.S.
- 标题: Modeling ionic conductivity and activation energy in garnet-structured solid electrolytes: the role of composition, grain boundaries and processing
- 期刊: Solid State Ionics
- DOI: 10.1016/j.ssi.2023.116293
- 摘要: All-solid-state batteries (ASSBs) are one of the most forthcoming elements of the electrochemical energy systems of new generation. One of the most attractive perspectives of using all-solid-state batteries as the platform for energy storage is the increased safety, energy density and possible device miniaturization. During the last decades the intensive research of the solid state electrolyte materials has been observed. Among the most investigated and attractive candidates for Li-ion batteries one can distinguish the garnet-structured solid electrolytes, NASICONs, LGPS, amorphous LiPON electrolytes and argyrodites. Despite the ever-growing interest to ASSB technologies there is a room in their chemistry to be explored, particularly, concerning the aspects of the defects, lattice dynamics, strain, grain-boundaries and facet-engineering. The aim of this study is to investigate the impact of composition, grain boundaries and the synthesis on the Li-ion conductivity and activation energy values in garnet-structured solid electrolytes based on the experimental data and the results of machine learning analysis. © 2023

### 总序号 104 / 274｜RE104
- ZoteroKey: URI5XHUK
- 相关性等级: A
- 发表年份: 2023
- 作者: Kireeva, N.V.; Tsivadze, A.Y.; Pervov, V.S.
- 标题: Predicting ionic conductivity in thin films of garnet electrolytes using machine learning
- 期刊: Batteries
- DOI: 10.3390/batteries9090430
- 摘要: All-solid-state batteries (ASSBs) are the important attributes of the forthcoming technologies for electrochemical energy storage. A key element of ASSBs is the solid electrolyte materials. Garnets are considered promising candidates for solid electrolytes of ASSBs due to their chemical stability with Li metal anodes, reasonable kinetic characteristics ((Formula presented.) (Formula presented.) ∼ 10 (Formula presented.) –10 (Formula presented.) S · cm (Formula presented.)) and a wide electrochemical window. This study is aimed at the analysis of the experimental data available for garnet thin films, examining the ionic conductivity through the film/substrate lattice mismatch, the elastic properties and the difference in the thermal expansion characteristics of the film and the substrate, the deposition temperature of the film, and the melting point and the dielectric constant of the substrate. Based on the results of this analysis and by introducing the corresponding characteristics involved as the descriptors, the quantitative models for predicting the ionic conductivity values were developed. Some important characteristic features for ion transport in garnet films, which are primarily concerned with the film/substrate misfit, elastic properties, deposition temperature, cation segregation and the space charge effects, are discussed. © 2023 by the authors.

### 总序号 105 / 274｜RE105
- ZoteroKey: 925WM4KJ
- 相关性等级: B
- 发表年份: 2022
- 作者: Kohtz, S.; Xu, Y.; Zheng, Z.; Wang, P.
- 标题: Physics-informed machine learning model for battery state of health prognostics using partial charging segments
- 期刊: Mechanical Systems and Signal Processing
- DOI: 10.1016/j.ymssp.2022.109002
- 摘要: The accurate and efficient estimation of battery state-of-health (SoH) is an ever-significant issue for applications of lithium-ion batteries (LIBs). Physics-of-failure (PoF) and machine-learning (ML) approaches have shown success in the field of prognostics and health management. However, accurate prediction of these models depends on clear understandings of complicated underlying physics, or full access to massive historical usage data of the system, which are not always obtainable in the engineering applications. Studies on physics-informed ML frameworks have gained attention because they embed physics knowledge into ML algorithms; recently, this method has demonstrated the potential to enhance performance over traditional model-based techniques, particularly when handling highly non-linear complex systems, such as LIBs. In this study, an advanced physics-informed ML (PIML) framework is proposed for the LIB SoH estimation, which includes three steps. The physics-based finite element (FE) model is firstly used to calculate the influences of the dominating aging mode, i.e., the solide electrolyte interface (SEI) growth on anode particle surfaces, and on capacity loss of LIB under various operating conditions. Then, the FE results are fused with experimental data from NASA Ames Prognostics Center of Excellence to construct a multi-fidelity model. Lastly, the Gaussian Process Regression (GPR) model is trained to create the mapping between voltage curves and the corresponding SEI thickness. A case study with the partial charging voltage segment as input is introduced to validate the PIML framework. Overall, the framework demonstrates a favorable performance for SoH estimation, as well as providing a basis for future online estimation frameworks. © 2022 Elsevier Ltd

### 总序号 106 / 274｜RE106
- ZoteroKey: QY9KX2N8
- 相关性等级: A
- 发表年份: 2022
- 作者: Komori, C.; Ishikawa, S.; Nunoshita, K.; So, M.; Kimura, N.; Inoue, G.; Tsuge, Y.
- 标题: Stress prediction of the particle structure of all-solid-state batteries by numerical simulation and machine learning
- 期刊: Frontiers in Chemical Engineering
- DOI: 10.3389/fceng.2022.836282
- 摘要: All-Solid-state batteries (ASSBs) are non-flammable and safe and have high capacities. Thus, ASSBs are expected to be commercialized soon for use in electric vehicles. However, because the electrode active material (AM) and solid electrolyte (SE) of ASSBs are both solid particles, the contact between the particles strongly affects the battery characteristics, yet the correlation between the electrode structure and the stress at the contact surface between the solids remains unknown. Therefore, we used the results of numerical simulations as a dataset to build a machine learning model to predict the battery performance of ASSBs. Specifically, the discrete element method (DEM) was used for the numerical simulations. In these simulations, AM and SE particles were used to fill a model of the electrode, and force was applied from one direction. Thus, the stress between the particles was calculated with respect to time. Using the simulations, we obtained a sufficient data set to build a machine learning model to predict the distribution of interparticle stress, which is difficult to measure experimentally. Promisingly, the stress distribution predicted by the constructed machine learning model showed good agreement with the stress distribution calculated by DEM. © © 2022 Komori, Ishikawa, Nunoshita, So, Kimura, Inoue and Tsuge.

### 总序号 107 / 274｜RE107
- ZoteroKey: Z529QZ8A
- 相关性等级: A
- 发表年份: 2023
- 作者: Kouroudis, I.; Gößwein, M.; Gagliardi, A.
- 标题: Utilizing data-driven optimization to automate the parametrization of kinetic monte carlo models
- 期刊: Journal of Physical Chemistry A
- DOI: 10.1021/acs.jpca.3c02482
- 摘要: Kinetic Monte Carlo (kMC) simulations are a popular tool to investigate the dynamic behavior of stochastic systems. However, one major limitation is their relatively high computational costs. In the last three decades, significant effort has been put into developing methodologies to make kMC more efficient, resulting in an enhanced runtime efficiency. Nevertheless, kMC models remain computationally expensive. This is in particular an issue in complex systems with several unknown input parameters where often most of the simulation time is required for finding a suitable parametrization. A potential route for automating the parametrization of kinetic Monte Carlo models arises from coupling kMC with a data-driven approach. In this work, we equip kinetic Monte Carlo simulations with a feedback loop consisting of Gaussian Processes (GPs) and Bayesian optimization (BO) to enable a systematic and data-efficient input parametrization. We utilize the results from fast-converging kMC simulations to construct a database for training a cheap-to-evaluate surrogate model based on Gaussian processes. Combining the surrogate model with a system-specific acquisition function enables us to apply Bayesian optimization for the guided prediction of suitable input parameters. Thus, the amount of trial simulation runs can be considerably reduced facilitating an efficient utilization of arbitrary kMC models. We showcase the effectiveness of our methodology for a physical process of growing industrial relevance: the space-charge layer formation in solid-state electrolytes as it occurs in all-solid-state batteries. Our data-driven approach requires only 1-2 iterations to reconstruct the input parameters from different baseline simulations within the training data set. Moreover, we show that the methodology is even capable of accurately extrapolating into regions outside the training data set which are computationally expensive for direct kMC simulation. Concluding, we demonstrate the high accuracy of the underlying surrogate model via a full parameter space investigation eventually making the original kMC simulation obsolete. © 2023 The Authors. Published by American Chemical Society.

### 总序号 108 / 274｜RE108
- ZoteroKey: B8J3CTQV
- 相关性等级: D
- 发表年份: 1985
- 作者: Kovách, S.K.; Chornokozha, T.S.; Gorodyskii, A.V.; Vas'ko, A.T.
- 标题: MODIFICATION OF THE CdSe PHOTOELECTRODE AND THE STRUCTURE OF THE SEMICONDUCTOR-ELECTROLYTE BOUNDARY
- 期刊: Soviet Progress in Chemistry (English Translation of Ukrainskii Khimicheskii Zhurnal)
- DOI: 
- 摘要: The effect was studied of chemical etching and ionic treatment of the surface of CdSe photoelectrodes on the structure of the semiconductor electrode-sulfide-polysulfide electrolyte boundary. The potential distribution between the Helmholtz layer and the region of the space charge of the semiconductor, the density of surface electronic states, and their distribution with respect to energies, and also the capacitance of the Helmholtz layer were calculated from results of measurements of the photopotential dependence on the dark potential. The energy scheme of the CdSe-sulfide-polysulfide electrolyte boundary was constructed with consideration of the existence of a region of potentials, in which partial fixing of the Fermi level occurs. It was shown that ionic treatment decreases the concentration of surface electronic states, which leads to an increase in effectiveness of transformation of light energy.

### 总序号 109 / 274｜RE109
- ZoteroKey: 5NC9RAIP
- 相关性等级: D
- 发表年份: 2019
- 作者: Lee, J.; Kim, S.; Lee, C.
- 标题: Surface drying for brittle material coating without crack defects in large-area roll-to-roll coating system
- 期刊: International Journal of Precision Engineering and Manufacturing - Green Technology
- DOI: 10.1007/s40684-019-00104-6
- 摘要: In this study, we determined the root cause of cracks in a large-area yttria-stabilized zirconia (YSZ) coating using the roll-to-roll (R2R) slot-die coating process followed by experimental verifications. To coat brittle material without cracks, we proposed a surface drying method that maintains sufficient ductility of the dried layer to help endure bending stresses in the web transporting and winding sections. The experimental results demonstrate that the YSZ layer after surface drying has ductile characteristics and is not transferred to the roll surface in contact with the dried layer during web transport. The YSZ layer fabricated using the slot-die coating and surface drying exhibits superior roughness (6.43% of thickness of the layer) and no cracks, verifying the effectiveness of the proposed alternative. This study demonstrates that brittle materials can be fabricated using the large-area R2R coating system along with surface drying, and suggests the feasibility of the high-throughput fabrication of solid oxide fuel cells with brittle electrolyte layers. © 2019, Korean Society for Precision Engineering.

### 总序号 110 / 274｜RE110
- ZoteroKey: I6ZZPTQ9
- 相关性等级: A
- 发表年份: 2023
- 作者: Lee, T.; Qi, J.; Gadre, C.A.; Huyan, H.; Ko, S.-T.; Zuo, Y.; Du, C.; Li, J.; Aoki, T.; Wu, R.; Luo, J.; Ong, S.P.; Pan, X.
- 标题: Atomic-scale origin of the low grain-boundary resistance in perovskite solid electrolyte Li0.375Sr0.4375Ta0.75Zr0.25O3
- 期刊: Nature Communications
- DOI: 10.1038/s41467-023-37115-6
- 摘要: Oxide solid electrolytes (OSEs) have the potential to achieve improved safety and energy density for lithium-ion batteries, but their high grain-boundary (GB) resistance generally is a bottleneck. In the well-studied perovskite oxide solid electrolyte, Li<inf>3x</inf>La<inf>2/3-x</inf>TiO<inf>3</inf> (LLTO), the ionic conductivity of grain boundaries is about three orders of magnitude lower than that of the bulk. In contrast, the related Li<inf>0.375</inf>Sr<inf>0.4375</inf>Ta<inf>0.75</inf>Zr<inf>0.25</inf>O<inf>3</inf> (LSTZ0.75) perovskite exhibits low grain boundary resistance for reasons yet unknown. Here, we use aberration-corrected scanning transmission electron microscopy and spectroscopy, along with an active learning moment tensor potential, to reveal the atomic scale structure and composition of LSTZ0.75 grain boundaries. Vibrational electron energy loss spectroscopy is applied for the first time to reveal atomically resolved vibrations at grain boundaries of LSTZ0.75 and to characterize the otherwise unmeasurable Li distribution therein. We find that Li depletion, which is a major reason for the low grain boundary ionic conductivity of LLTO, is absent for the grain boundaries of LSTZ0.75. Instead, the low grain boundary resistivity of LSTZ0.75 is attributed to the formation of a nanoscale defective cubic perovskite interfacial structure that contained abundant vacancies. Our study provides new insights into the atomic scale mechanisms of low grain boundary resistivity. © 2023, The Author(s).

### 总序号 111 / 274｜RE111
- ZoteroKey: V37BQAY6
- 相关性等级: B
- 发表年份: 2014
- 作者: Leite, M.S.; Ruzmetov, D.; Li, Z.; Bendersky, L.A.; Bartelt, N.C.; Kolmakov, A.; Talin, A.A.
- 标题: Insights into capacity loss mechanisms of all-solid-state Li-ion batteries with Al anodes
- 期刊: Journal of Materials Chemistry A
- DOI: 10.1039/c4ta03716b
- 摘要: The atomistic mechanism for lithiation/delithiation in all-solid-state batteries is still an open question, and the 'holy grail' to engineer devices with extended lifetime. Here, by combining real-time scanning electron microscopy in ultra-high vacuum with electrochemical cycling, we quantify the dynamic degradation of Al anodes in Li-ion all-solid-state batteries, a promising alternative for ultra lightweight devices. We find that AlLi alloy mounds are formed on the top surface of the Al anode and that degradation of battery capacity occurs because of Li trapped in them. Our approach establishes a new platform for probing the real-time degradation of electrodes, and can be expanded to other complex systems, allowing for high throughput characterization of batteries with nanoscale resolution. © The Royal Society of Chemistry 2014.

### 总序号 112 / 274｜RE112
- ZoteroKey: Z9DVWSRZ
- 相关性等级: A
- 发表年份: 2025
- 作者: Li, B.Y.; Karan, V.; Kaplan, A.D.; Wen, M.; Persson, K.A.
- 标题: An atomistic study of reactivity in solid-state electrolyte interphase formation for Li/Li7P3S11
- 期刊: Journal of Physical Chemistry C
- DOI: 10.1021/acs.jpcc.5c03589
- 摘要: Lithium metal batteries offer superior volumetric and gravimetric specific capacities compared to those based on traditional graphite anodes. Although advancements in solid-state electrolytes address safety concerns, challenges remain, particularly regarding interphase formation in lithium metal anodes. This work presents a computational framework based on high-throughput first-principles density functional theory and machine-learning interatomic potentials (MLIPs) including automated iterative, active learning to enable robust computational exploration of interphase formation between lithium metal anodes and an inorganic solid-state electrolyte. As a demonstration, we apply the framework to a Li/Li<inf>7</inf>P<inf>3</inf>S<inf>11</inf>interface and find that it accurately identifies the experimentally observed, thermodynamically stable interphase products as well as their overall spatial arrangement within a heterogeneous, amorphous layered structure, with Li<inf>2</inf>S domains of nanocrystallinity. Our simulations show two stages, a fast and slow diffusion reaction regime, that corroborate the relative phase formation rate of Li<inf>x</inf>P, Li<inf>2</inf>S, and Li<inf>3</inf>P. Using the Onsager transport theory, we capture time-dependent ionic diffusion within the reacting interface, including cross-correlation effects. We found that cross-correlation effects between Li–P and P–S ionic motion significantly influence P-ion diffusion, making it highly sensitive to the local environment and potentially leading to “kinetic trapping” of Li–P phases. The passivation of the interface is shown as the ionic fluxes all approach zero, effectively halting interphase growth. © 2025 The Authors. Published by American Chemical Society

### 总序号 113 / 274｜RE113
- ZoteroKey: AMCU5UTS
- 相关性等级: C
- 发表年份: 2024
- 作者: Li, C.; Farrell, S.; Gilbert, B.; Zarzycki, P.
- 标题: Deep neural network surrogate for surface complexation model of metal oxide/electrolyte interface
- 期刊: Computational Materials Science
- DOI: 10.1016/j.commatsci.2024.112932
- 摘要: Hypothesis: Surface Complexation Models (SCM) are one of the most successful geochemical thermodynamics models of the speciation and charging of the mineral/electrolyte interface. However, finding unique and transferable SCM parameter values by fitting experimental data using existing numerical solvers is often challenging. We hypothesized that SCM surrogates built using Artificial Intelligence algorithms provide an alternative strategy for determining model parameter values and thus offer an ultrafast prediction of electrical double layer characteristics of metal oxide/electrolyte interface. Experiments: We generated synthetic datasets of surface charge and electrokinetic potential as a function of pH, ionic strength, varying site densities, acidity, and ion-affinities of mineral surfaces using the 2-pK Triple Layer Model - one of the most used generic SCM. We explored a wide range of types of mineral surfaces using random walks in the parameter space. Next, we trained and validated two AI surrogates using our synthetic SCM data. Findings: We showed that AI-SCM surrogates for oxide/electrolyte interfaces are possible and cost-effective. They allow ultrafast and accurate SCM parametrization using synthetic data. AI-SCM can predict thermodynamic parameters from just a few titration data points, such as ion affinities and proton binding constants. What is more, the computational strategy we presented here to surrogate geochemical models by pre-trained AI architectures is more universal and can be applied to other geochemical/thermodynamic models – replacing the computationally expensive solvers with trained AI, thus minimizing computing costs and speeding up data analysis. © 2024 The Author(s)

### 总序号 114 / 274｜RE114
- ZoteroKey: 8CTINAEL
- 相关性等级: D
- 发表年份: 2022
- 作者: Li, C.; Zarzycki, P.
- 标题: A computational pipeline to generate a synthetic dataset of metal ion sorption to oxides for AI/ML exploration
- 期刊: Frontiers in Nuclear Engineering
- DOI: 10.3389/fnuen.2022.977743
- 摘要: The charged mineral/electrolyte interfaces are ubiquitous in the surface and subsurface–including the surroundings of the geological disposal sites for radioactive waste. Therefore, understanding how ions interact with charged surfaces is critically important for predicting radionuclide mobility in the case of waste leakage. At present, the Surface Complexation Models (SCMs) are the most successful thermodynamic frameworks to describe ion retention by mineral surfaces. SCMs are interfacial speciation models that account for the effect of the electric field generated by charged surfaces on sorption equilibria. These models have been successfully used to analyze and interpret a broad range of experimental observations including potentiometric and electrokinetic titrations or spectroscopy. Unfortunately, many of the current procedures to solve and fit SCM to experimental data are not optimal, which leads to a non-transferable or non-unique description of interfacial electrostatics and consequently of the strength and extent of ion retention by mineral surfaces. Recent developments in Artificial Intelligence (AI) offer a new avenue to replace SCM solvers and fitting algorithms with trained AI surrogates. Unfortunately, there is a lack of a standardized dataset covering a wide range of SCM parameter values available for AI exploration and training–a gap filled by this study. Here, we described the computational pipeline to generate synthetic SCM data and discussed approaches to transform this dataset into AI-learnable input. First, we used this pipeline to generate a synthetic dataset of electrostatic properties for a broad range of the prototypical oxide/electrolyte interfaces. The next step is to extend this dataset to include complex radionuclide sorption and complexation, and finally, to provide trained AI architectures able to infer SCMs parameter values rapidly from experimental data. Here, we illustrated the AI-surrogate development using the ensemble learning algorithms, such as Random Forest and Gradient Boosting. These surrogate models allow a rapid prediction of the SCM model parameters, do not rely on an initial guess, and guarantee convergence in all cases. © © 2022 Li and Zarzycki.

### 总序号 115 / 274｜RE115
- ZoteroKey: ZQ27B7VL
- 相关性等级: A
- 发表年份: 2023
- 作者: Li, F.; Cheng, X.; Lu, G.; Yin, Y.-C.; Wu, Y.-C.; Pan, R.; Luo, J.-D.; Huang, F.; Feng, L.-Z.; Lu, L.-L.; Ma, T.; Zheng, L.; Jiao, S.; Cao, R.; Liu, Z.-P.; Zhou, H.; Tao, X.; Shang, C.; Yao, H.-B.
- 标题: Amorphous chloride solid electrolytes with high Li-ion conductivity for stable cycling of all-solid-state high-nickel cathodes
- 期刊: Journal of the American Chemical Society
- DOI: 10.1021/jacs.3c10602
- 摘要: Solid electrolytes (SEs) are central components that enable high-performance, all-solid-state lithium batteries (ASSLBs). Amorphous SEs hold great potential for ASSLBs because their grain-boundary-free characteristics facilitate intact solid-solid contact and uniform Li-ion conduction for high-performance cathodes. However, amorphous oxide SEs with limited ionic conductivities and glassy sulfide SEs with narrow electrochemical windows cannot sustain high-nickel cathodes. Herein, we report a class of amorphous Li-Ta-Cl-based chloride SEs possessing high Li-ion conductivity (up to 7.16 mS cm-1) and low Young’s modulus (approximately 3 GPa) to enable excellent Li-ion conduction and intact physical contact among rigid components in ASSLBs. We reveal that the amorphous Li-Ta-Cl matrix is composed of LiCl<inf>4</inf>3-, LiCl<inf>5</inf>4-, LiCl<inf>6</inf>5- polyhedra, and TaCl<inf>6</inf>- octahedra via machine-learning simulation, solid-state 7Li nuclear magnetic resonance, and X-ray absorption analysis. Attractively, our amorphous chloride SEs exhibit excellent compatibility with high-nickel cathodes. We demonstrate that ASSLBs comprising amorphous chloride SEs and high-nickel single-crystal cathodes (LiNi<inf>0.88</inf>Co<inf>0.07</inf>Mn<inf>0.05</inf>O<inf>2</inf>) exhibit ∼99% capacity retention after 800 cycles at ∼3 C under 1 mA h cm-2 and ∼80% capacity retention after 75 cycles at 0.2 C under a high areal capacity of 5 mA h cm-2. Most importantly, a stable operation of up to 9800 cycles with a capacity retention of ∼77% at a high rate of 3.4 C can be achieved in a freezing environment of −10 °C. Our amorphous chloride SEs will pave the way to realize high-performance high-nickel cathodes for high-energy-density ASSLBs. © 2023 American Chemical Society

### 总序号 116 / 274｜RE116
- ZoteroKey: FZX8ICZA
- 相关性等级: A
- 发表年份: 2022
- 作者: Li, F.; Cheng, X.; Lu, L.-L.; Yin, Y.-C.; Luo, J.-D.; Lu, G.; Meng, Y.-F.; Mo, H.; Tian, T.; Yang, J.-T.; Wen, W.; Liu, Z.-P.; Zhang, G.; Shang, C.; Yao, H.-B.
- 标题: Stable all-solid-state lithium metal batteries enabled by machine learning simulation designed halide electrolytes
- 期刊: Nano Letters
- DOI: 10.1021/acs.nanolett.2c00187
- 摘要: Solid electrolytes (SEs) with superionic conductivity and interfacial stability are highly desirable for stable all-solid-state Li-metal batteries (ASSLMBs). Here, we employ neural network potential to simulate materials composed of Li, Zr/Hf, and Cl using stochastic surface walking method and identify two potential unique layered halide SEs, named Li<inf>2</inf>ZrCl<inf>6</inf>and Li<inf>2</inf>HfCl<inf>6</inf>, for stable ASSLMBs. The predicted halide SEs possess high Li+conductivity and outstanding compatibility with Li metal anodes. We synthesize these SEs and demonstrate their superior stability against Li metal anodes with a record performance of 4000 h of steady lithium plating/stripping. We further fabricate the prototype stable ASSLMBs using these halide SEs without any interfacial modifications, showing small internal cathode/SE resistance (19.48 ω cm2), high average Coulombic efficiency (99.48%), good rate capability (63 mAh g-1at 1.5 C), and unprecedented cycling stability (87% capacity retention for 70 cycles at 0.5 C). © 2022 American Chemical Society. All rights reserved.

### 总序号 117 / 274｜RE117
- ZoteroKey: BCK85MKP
- 相关性等级: B
- 发表年份: 2024
- 作者: Li, J.-C.; Tang, J.; Tian, J.; Cheng, C.; Liao, Y.; Hu, B.; Yu, T.; Li, H.; Liu, Z.; Rao, Y.; Deng, Y.; Zhang, L.; Zhang, X.; Guo, S.; Zhou, H.
- 标题: From oxygen redox to sulfur redox: a paradigm for Li-rich layered cathodes
- 期刊: Journal of the American Chemical Society
- DOI: 10.1021/jacs.3c11569
- 摘要: The utilization of anionic redox chemistry provides an opportunity to further improve the energy density of Li-ion batteries, particularly for Li-rich layered oxides. However, oxygen-based hosts still suffer from unfavorable structural rearrangement, including the oxygen release and transition metal (TM)-ion migration, in association with the tenuous framework rooted in the ionicity of the TM-O bonding. An intrinsic solution, by using a sulfur-based host with strong TM-S covalency, is proposed here to buffer the lattice distortion upon the highly activating sulfur redox process, and it achieves howling success in stabilizing the host frameworks. Experimental results demonstrate the prolonged preservation of the layered sulfur lattice, especially the honeycomb superlattice, during the Li+ extraction/insertion process in contrast to the large structural degeneration in Li-rich oxides. Moreover, the Li-rich sulfide cathodes exhibited a negligible overpotential of 0.08 V and a voltage drop of 0.13 mV/cycle, while maintaining a substantial reversible capacity upon cycling. These superior electrochemical performances can be unambiguously ascribed to the much shorter trajectories of sulfur in comparison to those of oxygen revealed by molecular dynamics simulations at a large scale (∼30 nm) and a long time scale (∼300 ps) via high-dimensional neural network potentials during the delithiation process. Our findings highlight the importance of stabilizing host frameworks and establish general guidance for designing Li-rich cathodes with durable anionic redox chemistry. © 2024 American Chemical Society

### 总序号 118 / 274｜RE118
- ZoteroKey: XDJKV9TA
- 相关性等级: D
- 发表年份: 2025
- 作者: Li, R.; Zhao, W.; Fan, Z.; Zhang, M.; Li, J.; Li, R.; Zuo, Z.; Yang, X.
- 标题: Data-driven design of advanced magnesium-battery electrolyte via dynamic solvation models
- 期刊: Energy & Environmental Science
- DOI: 10.1039/d5ee01304f
- 摘要: Artificial intelligence (AI) facilitates electrolyte screening by correlating the complex physicochemical properties of solvent/clusters with battery performance. However, modeling and interpreting the high-dimensional relationships between the dynamic evolution of ion-solvent clusters and their electrochemical performance with machine learning remains challenging by using the traditional static model. In this work, we developed a dynamic solvation model by precisely extracting descriptors of the composition, solvation, and migration stages for solvated ions. Taking rechargeable magnesium batteries (RMBs) as the sample, the model reveals that the optimal anion-coordinated solvation structure for RMBs features ligand coordination numbers (CNs) of 2/3/4 and an atomic CN of 5, enhancing desolvation and solid electrolyte interphase formation. Additionally, the diffusion coefficient, crucial for ionic conductivity, is influenced by dielectric constants and solvent properties. An intelligent screening process based on this model identifies electrolytes that demonstrate a low overpotential and long cycle life in experimental validation, offering new perspectives on designing high-performance batteries using artificial intelligence. © 2025 The Royal Society of Chemistry.

### 总序号 119 / 274｜RE119
- ZoteroKey: FJBWKM65
- 相关性等级: B
- 发表年份: 2022
- 作者: Li, S.; Chen, Z.; Zhang, W.; Li, S.; Pan, F.
- 标题: High-throughput screening of protective layers to stabilize the electrolyte-anode interface in solid-state Li-metal batteries
- 期刊: Nano Energy
- DOI: 10.1016/j.nanoen.2022.107640
- 摘要: Solid-state Li-metal batteries have attracted growing interest over the years as a promising candidate for next-generation energy storage. Yet, the Li metal not only spontaneously reacts with most solid-state electrolytes (SSEs), but also triggers Li dendrite growth in the SSEs at a lower current density than traditional liquid electrolytes. Buffering the electrolyte-anode interface with a protective layer could be a viable solution to this problem. Herein, we search for candidate protective-layer materials from 2316 experimentally known Li-containing compounds using high-throughput first principles calculations. Tiered screening of both stability and electronic structure allows the identification of 5, 28 and 7 materials as suitable for protecting Li<inf>7</inf>La<inf>3</inf>Zr<inf>2</inf>O<inf>12</inf>, Li<inf>3</inf>PS<inf>4</inf> and LiTi<inf>2</inf>(PO<inf>4</inf>)<inf>3</inf>, respectively. We demonstrate that electron transfer from Li metal to SSE is successfully blocked by the protective layer to restrain the dendrite growth. This work enables a significant reduction of search space for materials discoveries in protective layer for solid-state Li-metal batteries. © 2022 Elsevier Ltd

### 总序号 120 / 274｜RE120
- ZoteroKey: D4FS779N
- 相关性等级: D
- 发表年份: 2023
- 作者: Li, Y.; Chen, X.-L.; Wang, W.-S.; Shi, Z.-W.; Zhu, L.-Q.
- 标题: Egg shell membrane based electrolyte gated oxide neuromorphic transistor
- 期刊: Wuli Xuebao/Acta Physica Sinica
- DOI: 10.7498/aps.72.20230411
- 摘要: In recent years, the study of neuromorphic devices has received extensive attention. It is becoming an important branch of the development of artificial intelligence technology. At the same time, natural biomaterials have several priorities, such as biodegradability, good biocompatibility, and non-toxicity, and have important value in novel portable intelligent systems. The egg shell membrane (ESM) is a fiber scaffold composed of highly crosslinked collagen, glycoprotein and cysteine-rich eggshell membrane proteins. It has porous morphology, thermal stability, mechanical strength, etc. Therefore, these protein-based fiber membranes have several potential applications, including nanocatalysts, microbial fuel cells, and adsorption of toxic dyes. This study adopts ESM as electrolyte, exhibiting extremely high proton conductivity of about 6.4×10–3 S/cm and extremely high electric-double-layer (EDL) capacitance of about 2.8 µF/cm2 at room temperature. Thus, it has extremely strong interfacial EDL electrostatic modulation capability. Then, indium tin oxide EDL transistor is fabricated by using a single step masking processing and magnetron sputtering deposition technology. The device exhibits typical n-type output curves and transfer curves at low operating voltage. In addition, transfer curves are scanned twice. It is observed that the curves approach to each other quite well, indicating the good stabilities. Owing to the extremely strong proton gating effects, the device exhibits excellent electrical performances. Specifically, ON/OFF ratio, mobility and sub-threshold swing are estimated to be about 2.5×106, about 3.2 cm2/(V·s), and about 213 mV/dec, respectively. With the unique interfacial EDL modulation activities of ESM, the transistor can mimic some important synaptic plasticity behaviors, such as excitatory postsynaptic current (EPSC) and paired pulse facilitation (PPF). With the increase of pre-synaptic spike amplitude, the EPSC value increases correspondingly. With the increase of pre-synaptic spike frequency, the EPSC grain increases, indicating the potentials in high-pass synaptic filtering. By loading 64 potentiation spikes and 64 depression spikes, multi-level synaptic weight can be updated, demonstrating potentiation activity and depression activity. Again, with the same potentiation spikes and depression spikes, synaptic weight value curves approach to each other quite well, indicating that the present ESM gated oxide neuromorphic transistor has good stability. Then, an artificial neural network is adopted to perform supervised learning with Modified National Institute of Standards and Technology (MNIST) database. For simulation, a two-layer multilayer perceptron (MLP) neural network with 400 input neurons, 100 hidden neurons and 10 output neurons is adopted. The best recognition accuracy is as high as 92.59%. The proposed ESM gated oxide neuromorphic transistors have certain potentials in low-cost biodegradable neuromorphic systems. © 2023 Institute of Physics, Chinese Academy of Sciences. All rights reserved.

### 总序号 121 / 274｜RE121
- ZoteroKey: PAHTCR4T
- 相关性等级: D
- 发表年份: 2024
- 作者: Li, Z.; Hu, Z.; Wang, Y.; Ouyang, R.
- 标题: Molecular dynamics simulation of Co-Fe-based perovskite oxide/water interfaces
- 期刊: Journal of Physical Chemistry C
- DOI: 10.1021/acs.jpcc.4c03394
- 摘要: Perovskite oxides have shown promising catalytic performances in the oxygen evolution reaction (OER), yet the intricate reconstruction at the oxide/electrolyte interfaces has complicated the understanding of the catalytic mechanism and hindered the rational design of catalysts. In this work, molecular dynamics (MD) simulations of perovskite oxide/water interfaces were performed based on on-the-fly machine learning potentials to provide atomistic insights into the influence of solvent on surface structure of the prototypical oxides Ba<inf>0.5</inf>Sr<inf>0.5</inf>Co<inf>0.75</inf>Fe<inf>0.25</inf>O<inf>3</inf> (BSCF) and Rb<inf>0.25</inf>Sr<inf>0.75</inf>Co<inf>0.5</inf>Fe<inf>0.5</inf>O<inf>3</inf> (RSCF). Results show that water plays important roles in many structural phenomena, in particular on transition metal-terminated surfaces. The presence of water facilitates the dynamic oxygen exchange between that in the lattice and that in water via the H-O bonding. Formation of surface peroxo species and gas O<inf>2</inf> molecules was observed, leaving tetragonal [CoO<inf>4</inf>H] surface units in each of which one oxygen is stabilized by forming the O-H bond. In addition, we found that the oxygens bonded to Co atoms are responsible for nearly all of the observed lattice-oxygen-related events due to the weaker bonding of O with Co than with Fe. In comparison to BSCF, no peroxo species and gas O<inf>2</inf> molecules were observed within the same simulation time length on RSCF because of the lower content of Co. These findings highlight the roles of water in surface reconstruction and the importance of Co for the reactivity of lattice oxygen. © 2024 American Chemical Society

### 总序号 122 / 274｜RE122
- ZoteroKey: SQS3XBN3
- 相关性等级: B
- 发表年份: 2025
- 作者: Li, Z.; Huang, J.; Ren, X.; Li, J.; Xiao, R.; Li, H.
- 标题: Mechanistic insights into temperature effects for ionic conductivity in Li6PS5Cl
- 期刊: Journal of Power Sources
- DOI: 10.1016/j.jpowsour.2025.236632
- 摘要: Ensuring solid-state lithium batteries perform well across a wide temperature range is crucial for their practical use. Molecular dynamics (MD) simulations can provide valuable insights into the temperature dependence of the battery materials, however, the high computational cost of ab initio MD poses challenges for simulating ion migration dynamics at low temperatures. To address this issue, accurate machine-learning interatomic potentials are trained, enabling efficient and reliable simulations of the ionic diffusion processes in Li<inf>6</inf>PS<inf>5</inf>Cl over a large temperature range for long-time evolution. Our study reveals the significant impact of subtle lattice parameter variations on Li＋ diffusion at low temperatures and identifies the increasing influence of surface contributions as the temperature decreases. Our findings elucidate the factors influencing low-temperature performance and present strategic guidance towards improving the performance of solid-state lithium batteries under these conditions. © 2025 Elsevier B.V.

### 总序号 123 / 274｜RE123
- ZoteroKey: 5AA9BQ4T
- 相关性等级: A
- 发表年份: 2025
- 作者: Li, Z.; Li, J.; Xie, C.; Butler, K.; Du, F.; Xie, Y.
- 标题: Large-scale simulation unveiled superior potassium-based solid electrolyte with high ionic conductivity and excellent electrochemical stability in M5YSi4 O12 (M=Li, K)
- 期刊: PRX Energy
- DOI: 10.1103/8wkh-238p
- 摘要: Simultaneously achieving interfacial stability and high room-temperature ionic conductivity (≥10-3 S/cm) in solid-state electrolytes is one of the most significant challenges in the development of all-solid-state batteries. In this study, by combining first-principles simulations and large-scale machine-learning molecular dynamics modeling, we demonstrate K5YSi4O12 is such an outstanding electrolyte for K-ion batteries that showcases both intrinsic interfacial stability with metal anode and fast ion diffusivity. Conversely, Li5YSi4O12 only exhibits mediocre performance for Li-ion batteries. Our results show Li5YSi4O12 is thermodynamically unstable and will be reduced by the metal anode, whereas thermodynamically stable K5YSi4O12 presents a wide electrochemical stability window of 0.00-3.27 V versus K/K+, suggesting it is stable in contact with potassium metal. The predicted ionic conductivity is 0.43 and 3.63 mS/cm for Li5YSi4O12 and K5YSi4O12, respectively. Moreover, a significant size effect has been observed in K5YSi4O12, where the accurate ionic conductivity can only be obtained through large-scale simulations. Further analysis reveals low energy barrier and long hopping distance are responsible for the higher ionic conductivity in K5YSi4O12. This work identifies an excellent electrolyte candidate for K-ion batteries and underscores the importance of scale in the modeling of ionic conductivity. © 2025 authors. Published by the American Physical Society. Published by the American Physical Society under the terms of the "https://creativecommons.org/licenses/by/4.0/"Creative Commons Attribution 4.0 International license. Further distribution of this work must maintain attribution to the author(s) and the published article's title, journal citation, and DOI.

### 总序号 124 / 274｜RE124
- ZoteroKey: 5VYNUDG4
- 相关性等级: A
- 发表年份: 2025
- 作者: Li, Z.; Ren, X.; Li, J.; Xiao, R.; Li, H.
- 标题: Gas–solid reaction dynamics on Li6PS5Cl surfaces: a case study of the influence of CO2and CO2/O2Atmospheres using AIMD and MLFF simulations
- 期刊: ACS Applied Energy Materials
- DOI: 10.1021/acsaem.5c01188
- 摘要: In recent years, rapid progress has been made in solid-state lithium batteries. Among various technologies, coating the surface of electrodes or electrolytes has proven to be an effective method to enhance the interfacial stability and improve the battery cycling performance. Recent experimental studies showed that gas–solid reactions offer a convenient approach to forming modified coating layers on the solid electrolyte. Here, we perform computational simulations to investigate this surface reaction process. Specifically, we simulated the gas–solid reactions of Li<inf>6</inf>PS<inf>5</inf>Cl(LPSC) solid-state electrolytes in pure CO<inf>2</inf>and in mixed CO<inf>2</inf>/O<inf>2</inf>atmospheres using ab initio molecular dynamics (AIMD) and machine-learning force fields (MLFF)-accelerated molecular dynamics (MD) approaches. In the former case, LPSC surfaces primarily form Li<inf>2</inf>CO<inf>2</inf>S because it is difficult to dissociate another oxygen atom from the second CO<inf>2</inf>molecule. While in a CO<inf>2</inf>/O<inf>2</inf>mixed atmosphere, the O<inf>2</inf>molecules preferentially adsorb onto the LPSC, which supplies oxygen sites for subsequent CO<inf>2</inf>adsorption to form carbonate −CO<inf>3</inf>units. This reaction pathway ultimately generates an interfacial product dominated by Li<inf>2</inf>CO<inf>3</inf>. These coatings exhibit distinct electronic and ionic conductivity characteristics, allowing the possibility of controlling coating compositions and configurations by adjusting the gas–solid reactions. Key criteria for applying this strategy are extracted from the current research. © 2025 American Chemical Society

### 总序号 125 / 274｜RE125
- ZoteroKey: RB87JVJH
- 相关性等级: D
- 发表年份: 2015
- 作者: Liao, R.; Hu, E.; Yang, L.; Yuan, Y.
- 标题: Space charge behavior in paper insulation induced by copper sulfide in high-voltage direct current power transformers
- 期刊: Energies
- DOI: 10.3390/en8088110
- 摘要: The main insulation system in high-voltage direct current (HVDC) transformer consists of oil-paper insulation. The formation of space charge in insulation paper is crucial for the dielectric strength. Unfortunately, space charge behavior changes because of the corrosive sulfur substance in oil. This paper presents the space charge behavior in insulation paper induced by copper sulfide generated by corrosive sulfur in insulation oil. Thermal aging tests of paper-wrapped copper strip called the pigtail model were conducted at 130 °C in laboratory. Scanning electron microscopy (SEM) was used to observe the surface of copper and paper. Pulse electroacoustic (PEA) and thermally stimulated current (TSC) methods were used to obtain the space charge behavior in paper. Results showed that both maximum and total amount of space charge increased for the insulation paper contaminated by semi-conductor chemical substance copper sulfide. The space charge decay rate of contaminated paper was significantly enhanced after the polarization voltage was removed. The TSC results revealed that copper sulfide increased the trap density and lowered the shallow trap energy levels. These results contributed to charge transportation by de-trapping and trapping processes. This improved charge transportation could be the main reason for the decreased breakdown voltage of paper insulation material. © 2015 by the authors.

### 总序号 126 / 274｜RE126
- ZoteroKey: XPHSTCQ3
- 相关性等级: C
- 发表年份: 2020
- 作者: Lin, Y.-Y.; Yong, A.X.B.; Gustafson, W.J.; Reedy, C.N.; Ertekin, E.; Krogstad, J.A.; Perry, N.H.
- 标题: Toward design of cation transport in solid-state battery electrolytes: structure-dynamics relationships
- 期刊: Current Opinion in Solid State and Materials Science
- DOI: 10.1016/j.cossms.2020.100875
- 摘要: Cation-conducting, solid-state electrolytes represent a burgeoning focus of battery research, offering the potential for enhanced safety profiles, durability, and wide electrochemical stability windows for high energy density. In this review, we focus primarily on the Li/Na ion conductivity as one of the requirements and limiting factors in development of solid-state electrolytes and secondarily on stability. We highlight experimental and computational methods leading to the current state of understanding of solid-state cation transport, with the goal of drawing out structure-property relationships that lead to design strategies. Topics covered include: descriptors and high-throughput search methodologies including machine learning for identification of fast cation conductors; defect chemistry and its relationship to conduction mechanisms including emerging understanding of frustration, disorder, and concerted ion migration; the impact of strain on transport; factors determining stability; and the role of microstructure and extended defects. We conclude certain sections and the overall review with an outlook for the field, offering ideas for necessary research directions to address knowledge and property gaps. © 2020

### 总序号 127 / 274｜RE127
- ZoteroKey: 9MR3RPAG
- 相关性等级: A
- 发表年份: 2019
- 作者: Liu, B.; Yang, J.; Yang, H.; Ye, C.; Mao, Y.; Wang, J.; Shi, S.; Yang, J.; Zhang, W.
- 标题: Rationalizing the interphase stability of lidoped-Li7La3Zr2O12: via automated reaction screening and machine learning
- 期刊: Journal of Materials Chemistry A
- DOI: 10.1039/c9ta06748e
- 摘要: Lithium metal batteries are a promising candidate for future high-energy-density energy storage. However, dendrite growth and the high reactivity of the Li metal anode result in low cycling efficiency and severe safety concerns. Here, we present a strategy to stabilize the lithium metal anode through cation doping in Li<inf>7</inf>La<inf>3</inf>Zr<inf>2</inf>O<inf>12</inf> (LLZOM, M = dopant). High-throughput automated reaction screening together with a machine learning approach are developed to evaluate possible reactions and the thermodynamic stability of the LiLLZOM interfaces under various chemical conditions. It is discovered that some dopants, such as M = Sc3+ (doping on Zr site), Ce3+ (La or Zr), Ac3+ (La), Y3+ (La or Zr), Tm3+ (La or Zr), Er3+ (La or Zr), Ho3+ (La or Zr), Dy3+ (La or Zr), Nd3+ (La or Zr), Tb3+ (La or Zr), Pr3+ (La), Pm3+ (La or Zr), Sm3+ (La or Zr), Gd3+ (La or Zr), Lu3+ (La), Ce4+ (Zr), Th4+ (Zr), and Pa5+ (Zr), exhibit thermodynamic stability against Li; while others, M = Ca2+ (La or Zr), Yb3+ (La), Br3+ (Li), Te4+ (Zr), Se4+ (Zr), S4+ (Zr), Hf4+ (Zr), Cl5+ (Zr), and I5+ (Zr), may lead to the spontaneous formation of a stable, passivating solid electrolyte interphase (SEI) layer on the Li metal, and alleviate dendritic lithium growth. From the machine learning approach, the formation energy of oxides M<inf>x</inf>O<inf>y</inf> emerges as the most crucial feature dominating the route of interface reactions, implying that the M-O bond strength governs the interface stability of the cation-doped LLZOM. The machine learning model then predicts 18 unexplored LLZOM systems, which are all validated in subsequent calculations. Our work offers practical insights for experimentalists into the selection of appropriate dopants in LLZO to stabilize Li metal anodes in solid-state batteries. © 2019 The Royal Society of Chemistry.

### 总序号 128 / 274｜RE128
- ZoteroKey: FAUNRICL
- 相关性等级: B
- 发表年份: 2022
- 作者: Liu, C.; Früchtl, H.; Irvine, J.T.S.; Bühl, M.
- 标题: Computational screening of anode coatings for garnet-type solid-state batteries
- 期刊: Batteries & Supercaps
- DOI: 10.1002/batt.202100357
- 摘要: Making use of a large materials database of DFT-derived structures and energies, we applied a high-throughput computational screening framework to identify lithium-containing oxides as potential anode coatings for lithium (Li) garnet. A preselection of candidate materials was made based on their phase stability, electrochemical stability, and chemical stability, as emerging from this database. Then first-principles calculations (periodic DFT calculations at the PBE level) were performed to further evaluate the Li-ion conductivity and Li wettability of these coatings. A total of 10 Li−M−O compounds (Li<inf>3</inf>BO<inf>3</inf>, LiAlO<inf>2</inf>, Li<inf>5</inf>AlO<inf>4</inf>, Li<inf>4</inf>SiO<inf>4</inf>, Li<inf>8</inf>SiO<inf>6</inf>, Li<inf>4</inf>TiO<inf>4</inf>, Li<inf>8</inf>TiO<inf>6</inf>, Li<inf>6</inf>Zr<inf>2</inf>O<inf>7</inf>, Li<inf>2</inf>HfO<inf>3</inf> and Li<inf>6</inf>Hf<inf>2</inf>O<inf>7</inf>) were identified as the most promising anode coatings. According to our findings, lithium concentration can affect the desired electrochemical stability and Li wettability in an opposing way. Compounds with high Li content tend to have low reduction potential with poor lithium wettability. Target materials may have a “sweet spot” in terms of Li content, where all key properties are balanced in an optimal way. © 2022 The Authors. Batteries & Supercaps published by Wiley-VCH GmbH.

### 总序号 129 / 274｜RE129
- ZoteroKey: RD48DNUV
- 相关性等级: D
- 发表年份: 2016
- 作者: Liu, F.; Zhang, S.-W.; Guo, W.-F.; Wei, Z.-G.; Chen, L.
- 标题: Inference of gene regulatory network based on local bayesian networks
- 期刊: PLOS Computational Biology
- DOI: 10.1371/journal.pcbi.1005024
- 摘要: The inference of gene regulatory networks (GRNs) from expression data can mine the direct regulations among genes and gain deep insights into biological processes at a network level. During past decades, numerous computational approaches have been introduced for inferring the GRNs. However, many of them still suffer from various problems, e.g., Bayesian network (BN) methods cannot handle large-scale networks due to their high computational complexity, while information theory-based methods cannot identify the directions of regulatory interactions and also suffer from false positive/negative problems. To overcome the limitations, in this work we present a novel algorithm, namely local Bayesian network (LBN), to infer GRNs from gene expression data by using the network decomposition strategy and false-positive edge elimination scheme. Specifically, LBN algorithm first uses conditional mutual information (CMI) to construct an initial network or GRN, which is decomposed into a number of local networks or GRNs. Then, BN method is employed to generate a series of local BNs by selecting the k-nearest neighbors of each gene as its candidate regulatory genes, which significantly reduces the exponential search space from all possible GRN structures. Integrating these local BNs forms a tentative network or GRN by performing CMI, which reduces redundant regulations in the GRN and thus alleviates the false positive problem. The final network or GRN can be obtained by iteratively performing CMI and local BN on the tentative network. In the iterative process, the false or redundant regulations are gradually removed. When tested on the benchmark GRN datasets from DREAM challenge as well as the SOS DNA repair network in E.coli, our results suggest that LBN outperforms other state-of-the-art methods (ARACNE, GENIE3 and NARROMI) significantly, with more accurate and robust performance. In particular, the decomposition strategy with local Bayesian networks not only effectively reduce the computational cost of BN due to much smaller sizes of local GRNs, but also identify the directions of the regulations. © 2016 Liu et al.

### 总序号 130 / 274｜RE130
- ZoteroKey: T9WDY75P
- 相关性等级: A
- 发表年份: 2026
- 作者: Liu, W.; Liu, Z.; Lv, S.
- 标题: Thermal monitoring modeling of solid-state batteries: decoding temperature inhomogeneity via machine learning of interfacial heat generation
- 期刊: Applied Energy
- DOI: 10.1016/j.apenergy.2025.127037
- 摘要: Solid-state batteries (SSBs) are promising candidates for next-generation energy storage devices, leveraging lithium metal anodes to achieve higher energy density and enhanced safety. However, nonuniform temperature distributions under high-rate cycling significantly impact the cycle life and rate capability of SSBs, thereby limiting their widespread application. These macroscopic performance variations arise from microstructural heterogeneities at solid–solid interfaces, which induce complex nonlinear pathways leading to thermal inhomogeneity. Consequently, elucidating the mechanisms by which solid–solid interfaces influence thermal behavior and establishing their nonlinear correlations necessitate an integrated characterization and modeling approach. In this work, we present a machine learning-assisted modeling framework that decodes the relationship between interfacial nonlinear heat generation and spatial thermal inhomogeneity in SSBs. Morphological characterizations, including SEM observations, reveal localized structural changes and interfacial cracking in regions of high temperature. Based on these findings, an equivalent circuit model (ECM) guided by electrochemical impedance spectroscopy (EIS) is developed, and a nonlinear heat generation model is constructed using a CNN–LSTM–Transformer architecture. The model accurately captures the spatially resolved, interface-driven nonlinear heat behavior and predicts two-dimensional thermal distributions with high fidelity. The overall prediction accuracy reaches 99.84%, with a maximum deviation below 0.56 °C. This approach provides a numerical foundation for the study of nonlinear interfacial heat generation, allowing quantification of the heat generation rates associated with different solid electrolytes and interface engineering strategies, and supports the development of safer, higher-energy-density solid-state electrolytes and interface designs. © 2025

### 总序号 131 / 274｜RE131
- ZoteroKey: 29U6284B
- 相关性等级: C
- 发表年份: 2025
- 作者: Liu, Y.; Chen, H.; Yao, L.; Ding, J.; Chen, S.; Wang, Z.
- 标题: A physics-guided approach for accurate battery SOH estimation using RCMHCRE and BatteryPINN
- 期刊: Advanced Engineering Informatics
- DOI: 10.1016/j.aei.2025.103211
- 摘要: Accurate monitoring of a battery's state of health (SOH) is crucial for ensuring reliable operation. Data-driven methods for SOH estimation often involve complex feature extraction strategies and models that are difficult to interpret, limiting their generalizability. To overcome these challenges, this paper presents a battery SOH estimation method based on the refined composite multiscale Hilbert cumulative residual entropy algorithm (RCMHCRE) and the battery physical information neural network (BatteryPINN). First, the proposed RCMHCRE algorithm is applied to automatically extract high-quality health features from the battery's voltage and current data, serving as the feature engineering in this study. Second, the network structure of BatteryPINN is developed for SOH prediction, based on the mathematical theory of solid electrolyte interphase (SEI) membrane growth. The proposed strategy enables BatteryPINN to be constrained by the battery aging mechanism during training, thereby ensuring that the network adheres to the underlying physical laws during propagation. To validate the effectiveness of the proposed method, a four-month battery aging experiment is conducted, and a dataset is constructed. Experimental results from three datasets demonstrate that the proposed method offers significant advantages in health feature extraction and SOH estimation compared to other state-of-the-art battery SOH estimation methods, achieving prediction accuracies of less than 1% for both RMSE and MAPE metrics. © 2025 Elsevier Ltd

### 总序号 132 / 274｜RE132
- ZoteroKey: UGJ4UW5R
- 相关性等级: A
- 发表年份: 2024
- 作者: Lomeli, E.G.; Ransom, B.; Ramdas, A.; Jost, D.; Moritz, B.; Sendek, A.D.; Reed, E.J.; Devereaux, T.P.
- 标题: Predicting reactivity and passivation of solid-state battery interfaces
- 期刊: ACS Applied Materials & Interfaces
- DOI: 10.1021/acsami.4c06095
- 摘要: In this work, we build a computationally inexpensive, data-driven model that utilizes atomistic structure information to predict the reactivity of interfaces between any candidate solid-state electrolyte material and a Li metal anode. This model is trained on data from ab initio molecular dynamics (AIMD) simulations of the time evolution of the solid electrolyte-Li metal interfaces for 67 different materials. Predicting the reactivity of solid-state interfaces with ab initio techniques remains an elusive challenge in materials discovery and informatics, and previous work on predicting interfacial compatibility of solid-state Li-ion electrolytes and Li metal anodes has focused mainly on thermodynamic convex hull calculations. Our framework involves training machine learning models on AIMD data, thereby capturing information on both kinetics and thermodynamics, and then leveraging these models to predict the reactivity of thousands of new candidates in the span of seconds, avoiding the need for additional weeks-long AIMD simulations. We identify over 300 new chemically stable and over 780 passivating solid electrolytes that are predicted to be thermodynamically unfavored. Our results indicate many potential solid-state electrolyte candidates have been incorrectly labeled unstable via purely thermodynamic approaches using density functional theory (DFT) energetics, and that the pool of promising, Li-stable solid-state electrolyte materials may be much larger than previously thought from screening efforts. To showcase the value of our approach, we highlight two borate materials that were identified by our model and confirmed by further AIMD calculations to likely be highly conductive and chemically stable with Li: LiB<inf>13</inf>C<inf>2</inf> and LiB<inf>12</inf>PC. © 2024 The Authors. Published by American Chemical Society.

### 总序号 133 / 274｜RE133
- ZoteroKey: SYLGB725
- 相关性等级: C
- 发表年份: 2023
- 作者: Lu, P.; Xia, Y.; Sun, G.; Wu, D.; Wu, S.; Yan, W.; Zhu, X.; Lu, J.; Niu, Q.; Shi, S.; Sha, Z.; Chen, L.; Li, H.; Wu, F.
- 标题: Realizing long-cycling all-solid-state Li-In||TiS2 batteries using Li6+xMxAs1-xS5I (M=Si, Sn) sulfide solid electrolytes
- 期刊: Nature Communications
- DOI: 10.1038/s41467-023-39686-w
- 摘要: Inorganic sulfide solid-state electrolytes, especially Li<inf>6</inf>PS<inf>5</inf>X (X = Cl, Br, I), are considered viable materials for developing all-solid-state batteries because of their high ionic conductivity and low cost. However, this class of solid-state electrolytes suffers from structural and chemical instability in humid air environments and a lack of compatibility with layered oxide positive electrode active materials. To circumvent these issues, here, we propose Li<inf>6+x</inf>M<inf>x</inf>As<inf>1-x</inf>S<inf>5</inf>I (M=Si, Sn) as sulfide solid electrolytes. When the Li<inf>6+x</inf>Si<inf>x</inf>As<inf>1-x</inf>S<inf>5</inf>I (x = 0.8) is tested in combination with a Li-In negative electrode and Ti<inf>2</inf>S-based positive electrode at 30 °C and 30 MPa, the Li-ion lab-scale Swagelok cells demonstrate long cycle life of almost 62500 cycles at 2.44 mA cm−2, decent power performance (up to 24.45 mA cm−2) and areal capacity of 9.26 mAh cm−2 at 0.53 mA cm−2. © 2023, The Author(s).

### 总序号 134 / 274｜RE134
- ZoteroKey: V32RCQYN
- 相关性等级: A
- 发表年份: 2025
- 作者: Lu, Z.; Wu, H.; Gao, Y.; Zhong, Z.
- 标题: Defect regulation of ionic conductivity in Li6PS5Cl based on a large-atom model for solid-state electrolytes
- 期刊: Kuei Suan Jen Hsueh Pao/Journal of the Chinese Ceramic Society
- DOI: 10.14062/j.issn.0454-5648.20250089
- 摘要: Introduction Solid-state electrolytes are critical for advancing lithium-ion battery technologies due to their potential to provide higher safety, improved energy density, and better long-term stability, compared to conventional liquid electrolytes. Among solid-state electrolytes, sulfide-based materials such as Li6PS5Cl (LPSC) are especially promising because of their high ionic conductivity, low interface impedance, and mechanical flexibility. LPSC has an argyrodite structure that inherently offers abundant lithium-ion migration pathways, ensuring efficient ionic transport. However, practical applications of LPSC are often hindered in the presence of intrinsic defects, such as lithium vacancies and LiCl substitutions, thus altering the local atomic environments and macroscopic ionic transport properties. Conventional computational methods like ab initio molecular dynamics (AIMD) offer a quantum-level precision, but are computationally prohibitive in large scales, whereas classical empirical potentials lack the accuracy to capture complex defect-induced local rearrangements. Therefore, developing a computational method that combines quantum accuracy with large-scale simulations remains an important challenge. Methods This study used a deep learning-based large-atom model (DPA-SSE), employing a "pretraining–fine-tuning–distillation" strategy specifically designed for sulfide solid electrolytes. Initially, the model was pretrained based on extensive density functional theory (DFT) data covering diverse sulfide materials and defect structures. Subsequently, it was fine-tuned using a carefully selected subset of 551 high-value DFT configurations specifically related to LPSC and its defect environments, chosen from a larger dataset of 11 631 configurations. These configurations included comprehensive DFT-calculated energies, atomic forces, and virial stress tensors. The fine-tuned model could achieve a quantum-level precision with a significantly reduced mean absolute error in predicting energies and forces. Finally, a distilled model was proposed via leveraging the fine-tuned model to label extensive datasets efficiently, enabling simulations of large-scale systems with thousands to millions of atoms in nanosecond time scales. Results and discussion The molecular dynamics simulations are conducted to systematically investigate the effect of LiCl defect concentration on the ionic conductivity in LPSC at different temperatures by the distilled DPA-SSE model. At a lower temperature (i.e., 333 K), the simulations show that introducing LiCl defects moderately improves the ionic conductivity, compared to pristine LPSC, indicating that defects at a low concentration can create a beneficial local disorder facilitating ion transport. However, at an elevated temperature (i.e., 500 K), the simulations clearly demonstrate a negative correlation between ionic conductivity and increasing defect concentrations. Specifically, the measured ionic conductivities at different defect concentrations (i.e., 0%, 3.8%, and 7.7%) are approximately 3.23 × 10–2, 2.06 × 10–2 S/cm, and 1.36 × 10–2 S/cm, respectively. The reduced ionic conductivity at higher defect concentrations is attributed to an increased structural instability, leading to a partial decomposition or a significant rearrangement of PS4 tetrahedral units, which form critical frameworks for efficient ion migration. The radial distribution function (RDF) analysis further corroborates these findings, showing intensified local coordination and disrupted ion diffusion pathways at higher defect levels. Conclusions This work demonstrated the feasibility and effectiveness of using a deep learning-based large-atom model to accurately and efficiently simulate ionic transport in defect-rich sulfide solid electrolytes. The "pretraining–fine-tuning–distillation" approach significantly reduced the computational cost associated with conventional quantum mechanical simulations, while maintaining a high predictive accuracy. This study provided valuable theoretical insights that could inform the design and optimization of high-performance solid-state electrolytes via revealing the intricate relationship among defect concentrations, local structural dynamics and ionic conductivity. Moreover, the methodological framework presented could have a broad applicability, offering a powerful and scalable computational tool for studying a variety of complex materials in energy storage applications. © 2025 Chinese Ceramic Society. All rights reserved.

### 总序号 135 / 274｜RE135
- ZoteroKey: CH89DVW7
- 相关性等级: C
- 发表年份: 2025
- 作者: Luo, Y.-F.; Chen, G.-J.; Liu, C.-L.; Chung, Y.-T.
- 标题: A neural network-driven method for state of charge estimation using dynamic AC impedance in lithium-ion batteries
- 期刊: Computers, Materials & Continua
- DOI: 10.32604/cmc.2025.061498
- 摘要: As lithium-ion batteries become increasingly prevalent in electric scooters, vehicles, mobile devices, and energy storage systems, accurate estimation of remaining battery capacity is crucial for optimizing system performance and reliability. Unlike traditional methods that rely on static alternating internal resistance (SAIR) measurements in an open-circuit state, this study presents a real-time state of charge (SOC) estimation method combining dynamic alternating internal resistance (DAIR) with artificial neural networks (ANN). The system simultaneously measures electrochemical impedance ∣Z∣ at various frequencies, discharge C-rate, and battery surface temperature during the discharge process, using these parameters for ANN training. The ANN, leveraging its superior nonlinear system modeling capabilities, effectively captures the complex nonlinear relationships between AC impedance and SOC through iterative training. Compared to other machine learning approaches, the proposed ANN features a simpler architecture and lower computational overhead, making it more suitable for integration into battery management system (BMS) microcontrollers. In tests conducted with Samsung batteries using lithium cobalt oxide cathode material, the method achieved an overall average error of merely 0.42% in self-validation, with mean absolute errors (MAE) for individual SOCs not exceeding 1%. Secondary validation demonstrated an overall average error of 1.24%, with MAE for individual SOCs below 2.5%. This integrated DAIR-ANN approach not only provides enhanced estimation accuracy but also simplifies computational requirements, offering a more effective solution for battery management in practical applications. © 2025 The Authors.

### 总序号 136 / 274｜RE136
- ZoteroKey: C626BJKB
- 相关性等级: C
- 发表年份: 2025
- 作者: Lv, Q.; Li, L.-A.; Zhang, X.; Wang, R.; Wen, N.; Xue, L.; Wang, H.; Shen, L.; Chen, D.; Ciucci, F.; Wang, J.
- 标题: Developing dynamic ion transport channels in polymer solid electrolytes for high-performance lithium metal batteries
- 期刊: Journal of the American Chemical Society
- DOI: 10.1021/jacs.5c05911
- 摘要: Solid polymer electrolytes (SPEs) are promising for next-generation solid-state lithium metal batteries owing to their electrochemical stability and high safety. However, limited ionic conductivity and poor interfacial stability have hindered their practical applications. To address these challenges, we propose a novel approach by incorporating trace amounts of sulfone (SL) into polyacrylic-based SPEs, purposely creating “dynamic ion transport channels.” Molecular dynamics simulations and experimental validation demonstrate that the optimal incorporation of SL (in situ-SL2) precisely tunes the solvation structure, establishing dense, multipoint coordination networks via gradient ion–dipole interactions. The inherent flexibility of SL facilitates rapid conformational changes and dynamic bridging with Li+ ions, reducing energy barriers for Li+ elastic hopping and thus enhancing ionic conductivity and lithium-ion transference numbers. Detailed interfacial analysis reveals that in situ SL2 SPE promotes the formation of a stable, inorganic-rich solid electrolyte interphase (SEI), effectively suppressing the metal dendrite growth. The LFP|In situ-SL2|Li cell exhibits over 91.7% capacity retention after 2000 cycles at 3 C, highlighting a superior performance and long-term stability. This work provides valuable insights into designing high-performance SPEs for long-lifetime and safe lithium metal batteries. © 2025 American Chemical Society

### 总序号 137 / 274｜RE137
- ZoteroKey: WE8KYWHC
- 相关性等级: B
- 发表年份: 2025
- 作者: Lv, Y.; Li, J.; Zhang, Z.; Liu, Y.; Yuan, J.; Lin, J.; Wang, X.
- 标题: Mixed ionic-electronic conduit of Ca2+ confined by two-dimensional multicomponent boron-carbon layers
- 期刊: Journal of Physics and Chemistry of Solids
- DOI: 10.1016/j.jpcs.2025.112842
- 摘要: Mixed ionic-electronic conductor (MIEC) materials have widespread applications in fuel cells, all-solid-state battery electrode interface modification materials, and memory devices. Here, we reveal the two-dimensional superionic conduction between graphene-like B–C layers in the Ca–B–C (Ca<inf>2</inf>BC<inf>11</inf>, CaBC<inf>5</inf>, CaB<inf>2</inf>C<inf>4</inf>, and CaB<inf>3</inf>C<inf>3</inf>) compounds. Through molecular dynamics simulations driven by high-precision machine learning potentials, which can be tuned within the range of 900–2100 K with defect concentrations as high as 4.8 %. We discovered that the vacancy mechanism between the hexagonal prism drives its superionic diffusion. The ratio of B and C within the framework can modify the covalent (ICOHP) and ionic (Bader) interactions between the compound and Ca2+, along with the interlayer spacing, thereby significantly influencing the superionic transition temperature. Furthermore, the superionic behavior across multiple phases obviates the need for synthesizing pure-phase materials. With excellent thermal and mechanical stability, these compounds of varying compositions are prospective candidates for high-temperature-resistant electrodes and interface enhancement materials and possess potential applications in many extreme conditions. © 2025 Elsevier Ltd

### 总序号 138 / 274｜RE138
- ZoteroKey: XBUN32UB
- 相关性等级: D
- 发表年份: 2024
- 作者: Ma, C.; Hou, Q.; Liu, C.; Liu, Y.; Duan, Y.; Zhang, C.; Chen, G.
- 标题: Exploring siamese network to estimate sea state bias of synthetic aperture radar altimeter
- 期刊: Frontiers in Marine Science
- DOI: 10.3389/fmars.2024.1432770
- 摘要: Sea state bias (SSB) is a crucial error of satellite radar altimetry over the ocean surface. For operational nonparametric SSB (NPSSB) models, such as two-dimensional (2D) or three-dimensional (3D) NPSSB, the solution process becomes increasingly complex and the construction of their regression functions pose challenges as the dimensionality of relevant variables increases. And most current SSB correction models for altimeters still follow those of traditional nadir radar altimeters, which limits their applicability to Synthetic Aperture Radar altimeters. Therefore, to improve this situation, this study has explored the influence of multi-dimensional SSB models on Synthetic Aperture Radar altimeters. This paper proposes a deep learning-based SSB estimation model called SNSSB, which employs a Siamese network framework, takes various multi-dimensional variables related to sea state as inputs, and uses the difference in sea surface height (SSH) at self-crossover points as the label. Experiments were conducted using Sentinel-6 self-crossover data from 2021 to 2023, and the model is evaluated using three main metrics: the variance of the SSH difference, the explained variance, and the SSH difference variance index (SVDI). The experimental results demonstrate that the proposed SNSSB model can further improve the accuracy of SSB estimation. On a global scale, compared to the traditional NPSSB, the multi-dimensional SNSSB not only decreases the variance of the SSH difference by over 11%, but also improves the explained variance by 5-10 cm2 in mid- and low-latitude regions. And the regional SNSSB also performs well, reducing the variance of the SSH difference by over 10% compared to the NPSSB. Additionally, the SNSSB model improves the computational efficiency by approximately 100 times. The favorable results highlight the potential of the multi-dimensional SNSSB in constructing SSB models, particularly the five-dimensional (5D) SNSSB, representing a breakthrough in overcoming the limitations of traditional NPSSB for constructing high-dimensional models. This study provides a novel approach to exploring the multiple influencing factors of SSB. © © 2024 Ma, Hou, Liu, Liu, Duan, Zhang and Chen.

### 总序号 139 / 274｜RE139
- ZoteroKey: 97IKHFV6
- 相关性等级: A
- 发表年份: 2020
- 作者: Mahbub, R.; Huang, K.; Jensen, Z.; Hood, Z.D.; Rupp, J.L.M.; Olivetti, E.A.
- 标题: Text mining for processing conditions of solid-state battery electrolyte
- 期刊: Electrochemistry Communications
- DOI: 10.1016/j.elecom.2020.106860
- 摘要: The search for safer next-generation lithium ion batteries has motivated development of solid-state electrolytes (SSEs), owing to their wide electrochemical potential window, high ionic conductivity (10−3 to 10−4 S cm−1) and good chemical stability with a wide range of high charge capacity electrode materials. Still, optimization of the processing conditions of SSEs without sacrificing the performance of the complete cell assembly remains challenging. Insights extracted from scientific literature can accelerate the optimization of processing protocols of SSEs, yet digesting the information scattered over thousands of journal articles is tedious and time consuming. In this work, we demonstrate the role of text mining to automatically compile materials synthesis parameters across tens of thousands of scholarly publications using machine learning and natural language processing techniques that glean information into the processing of sulfide and oxide-based Li SSEs. We also gain insight on low temperature synthesis of highly potential oxide-based Li garnet electrolytes, notably Li<inf>7</inf>La<inf>3</inf>Zr<inf>2</inf>O<inf>12</inf> (LLZO), which can reduce the interface complexities during integration of the SSE into cell assembly. This work demonstrates the use of text and data mining to expedite the development of all-solid-state Li metal batteries by guiding hypotheses during experimental design. © 2020 The Authors

### 总序号 140 / 274｜RE140
- ZoteroKey: JSDMFR5P
- 相关性等级: D
- 发表年份: 2012
- 作者: Mahmud, M.; Travalin, D.; Hussain, A.; Girardi, S.; Maschietto, M.; Felderer, F.; Vassanelli, S.
- 标题: Single LFP sorting for high-resolution brain-chip interfacing
- 期刊: 
- DOI: 10.1007/978-3-642-31561-9_37
- 摘要: Understanding cognition has fascinated many neuroscientists and made them put their efforts in deciphering the brain's information processing capabilities for cognition. Rodents perceive the environment through whisking during which tactile information is processed at the barrel columns of the somatosensory cortex (S1). The intra- and trans-columnar microcircuits in the barrel cortex segregate and integrate information during activation of this pathway. Local Field Potentials (LFPs) recorded from these barrel columns provide information about the microcircuits and the shape of the LFPs provide the fingerprint of the underlying neuronal network. Through a contour based sorting method, we could sort neuronal evoked LFPs recorded using high-resolution Electrolyte-Oxide- Semiconductor Field Effect Transistor (EOSFET) based neuronal probes. We also report that the latencies and amplitudes of the individual LFPs' shapes vary among the different clusters generated by the method. The shape specific information of the single LFPs thus can be used in commenting on the underlying neuronal network generating those signals. © 2012 Springer-Verlag.

### 总序号 141 / 274｜RE141
- ZoteroKey: EJBMC494
- 相关性等级: D
- 发表年份: 2009
- 作者: Maina, R.; Tumiatti, V.; Pompili, M.; Bartnikas, R.
- 标题: Corrosive sulfur effects in transformer oils and remedial procedures
- 期刊: 
- DOI: 10.1109/TDEI.2009.5361586
- 摘要: The behavior of corrosive sulfur in mineral oils is examined in terms of the failures observed in transformers, the surfaces of the copper sulfide covered conductors and degraded paper insulating tapes. The role of Dissolved Gas Analysis (DGA) in the evaluation of the risk of copper sulfide formation is described. The degree of corrosiveness of some sulfur compounds is examined and compared using a Kraft paper wrapped-copper test (Standard IEC 62535). The occurrence of DBDS as the most relevant corrosive compound is compared with the presence of other corrosive species in insulating mineral oils. A number of mitigation techniques for corrosive sulfur are described and evaluated. © 2006 IEEE.

### 总序号 142 / 274｜RE142
- ZoteroKey: DERA7HZB
- 相关性等级: B
- 发表年份: 2025
- 作者: Mandal, I.; Mannan, S.; Lu, Y.; Nand Gosvami, N.N.; Wondraczek, L.; Krishnan, N.M.A.
- 标题: Physics-informed machine learning for Na-ion conductivity and activation energy
- 期刊: Journal of Non-Crystalline Solids
- DOI: 10.1016/j.jnoncrysol.2025.123497
- 摘要: Glass-based electrolytes are promising for solid-state batteries due to the absence of grain boundaries. However, filtering the compositional space for suitable glass formulations is challenging due to the extremely wide compositional space of multicomponent glasses. Here, we consider a highly consistent dataset of sodium-ion conductive glasses for developing a physics-informed machine learning model (PIML) of ion conductivity and transport activation energy. The PIML achieves a remarkable 99% goodness of fit for conductivity, outperforming classical ML models. Moreover, it predicts conductivity (σ), activation energy (E<inf>a</inf>), and pre-exponential factor (σ<inf>0</inf>) at various temperatures, even for compositions beyond the training data. Incorporating the Arrhenius equation as a hard constraint enables physically meaningful predictions, especially at varying temperatures. Interpreting the PIML model using Shapley additive explanations (SHAP) highlights oxygen's substantial impact on E<inf>a</inf>. Aside from providing progress in the specific field of glass-based solid electrolytes, these findings highlight the ongoing importance of consistent experimental campaigns for high-quality ML predictions. © 2025 Elsevier B.V.

### 总序号 143 / 274｜RE143
- ZoteroKey: QTV3B79Z
- 相关性等级: D
- 发表年份: 2025
- 作者: Mangilli, A.; Moreau, T.; Maraldi, C.; Alves, M.; Gassot, O.; Egido, A.; Amarouche, L.; Piras, F.; Thibaut, P.; Boy, F.; Picot, N.; Borde, F.
- 标题: Optimal estimation of the geophysical parameters over ocean for the sentinel-6MF reference mission
- 期刊: IEEE Transactions on Geoscience and Remote Sensing
- DOI: 10.1109/TGRS.2025.3625270
- 摘要: Satellite radar altimetry has been used for over 30 years to measure sea surface height (SSH) variations to build records of essential climate variables like the mean sea level (MSL) for a robust assessment of climate change. A key step of the data processing toward this goal is the retracking, that is, the statistical analysis of the radar waveforms to estimate the geophysical parameters. For a robust and optimal estimation, retracking algorithms should account for a reliable waveform model, the time-varying instrumental point target response (PTR), and an accurate description of the waveform noise. However, this is not the case for the operational retracking solutions implemented in the ground segments, which specifically make use of an unweighted estimator, therefore not accounting for the waveform speckle noise. In this article, we present a novel computationally efficient retracking solution for Ku-band low resolution mode (LRM) data that accounts for both the in-flight PTR and a realistic waveform noise through a weighted estimator defined to be statistically equivalent to a maximum likelihood estimator. We consider two waveform models: the Adaptive model and the numerical Brown model, for a consistent comparison with operational retracking solutions. We focus on the current reference mission, Sentinel-6 MF, for which an accurate noise characterization is crucial to account for the pulse-to-pulse correlations resulting from the higher pulse repetition frequency (PRF) compared to conventional configurations. We demonstrate that the novel retracking solution is optimal, providing parameter uncertainties compatible with the Cramér–Rao bounds of minimum variance, and unbiased, while a bias up to 1 cm in the epoch estimation and suboptimality for all parameters is found for the unweighted solutions. We validated the algorithm on realistic simulations and applied it to one cycle of Sentinel-6MF LR 20-Hz data, demonstrating significant improvements in the precision of estimated parameter: ~60% for significant wave height (SWH), ~12% for the epoch, and ~50% for \sigma _{0} compared to current operational solutions. We report for the first time, geophysical parameter uncertainties consistently computed at 20 Hz as output of the retracker. We also introduce an innovative Bayesian approach for analyzing waveform data to complement current solutions, providing a robust method for the estimation of the parameter uncertainties and correlations. Finally, we perform a comprehensive analysis of parameter correlations on simulations and data, compared to theoretical expectations based on Fisher matrix analysis, demonstrating the importance of optimality for a correct estimation. Specifically, we show that the unweighted, suboptimal retracking solution significantly underestimates the epoch-SWH correlation by a factor of ~1.5 in the correlation coefficients, compared to the optimal solution and theoretical expectations. This could significantly impact the estimation of corrections such as sea state bias (SSB) and high-frequency adjustment (HFA), warranting further assessment. Overall, optimal retracking solutions should be considered to derive robust long-term sea-level records for climate research using past, current, and future altimetry missions. © 1980-2012 IEEE.

### 总序号 144 / 274｜RE144
- ZoteroKey: VU5LN8W5
- 相关性等级: D
- 发表年份: 2022
- 作者: Meng, J.; Wang, T.; Zhu, H.; Ji, L.; Bao, W.; Zhou, P.; Chen, L.; Sun, Q.-Q.; Zhang, D.W.
- 标题: Integrated In-sensor computing optoelectronic device for environment-adaptable artificial retina perception application
- 期刊: Nano Letters
- DOI: 10.1021/acs.nanolett.1c03240
- 摘要: With the development and application of artificial intelligence, there is an appeal to the exploitation of various sensors and memories. As the most important perception of human beings, vision occupies more than 80% of all the received information. Inspired by biological eyes, an artificial retina based on 2D Janus MoSSe was fabricated, which could simulate functions of visual perception with electronic/ion and optical comodulation. Furthermore, inspired by human brain, sensing, memory, and neuromorphic computing functions were integrated on one device for multifunctional intelligent electronics, which was beneficial for scalability and high efficiency. Through the formation of faradic electric double layer (EDL) at the metal-oxide/electrolyte interfaces could realize synaptic weight changes. On the basis of the optoelectronic performances, light adaptation of biological eyes, preprocessing, and recognition of handwritten digits were implemented successfully. This work may provide a strategy for the future integrated sensing-memory-processing device for optoelectronic artificial retina perception application. © 2021 American Chemical Society

### 总序号 145 / 274｜RE145
- ZoteroKey: HYCB4ZSH
- 相关性等级: D
- 发表年份: 2018
- 作者: Miao, X.; Miao, H.; Jia, Y.; Guo, Y.
- 标题: Using a stacked-autoencoder neural network model to estimate sea state bias for a radar altimeter
- 期刊: PLOS One
- DOI: 10.1371/journal.pone.0208989
- 摘要: This paper constructed a stacked-autoencoder neural network model (SAE model) to estimate sea state bias (SSB) based on radar altimeter data. Six cycles of the geophysical data record (GDR) from Jason-1/2 radar altimeters were used as a training dataset, and the other 2 cycles of the GDR from Jason-1/2 were used for testing. The inputs to this SAE model include the significant wave height (SWH), wind speed (U), sea surface height (SSH), backscatter coefficient (σ <inf>0</inf> ) and automatic gain control (AGC), and the model outputs the SSB. The model includes one input layer, three hidden layers and one output layer. The SSBs in the GDR of Jason-1/2 were obtained from a nonparametric model based on the SWH and U as input variables; thus, the model has high accuracy but low efficiency. The SSBs in the GDR of HY-2A were computed using a four-parameter parametric model that uses the SWH and U as input variables; therefore, this model’s computational speed is high but its accuracy is low. Thus, we used the HY-2A radar altimeter as an unseen validation dataset to evaluate the performance of the SAE model. Then, we analyzed the contrasting results of these methods, including the differences in the SSB, explained variance, residual error and operational efficiency. The results demonstrate not only that the accuracy of the SAE model is superior to that of the conventional parametric model but also that its operational efficiency is better than that of the nonparametric model. © 2018 Miao et al. This is an open access article distributed under the terms of the Creative Commons Attribution License, which permits unrestricted use, distribution, and reproduction in any medium, provided the original author and source are credited.

### 总序号 146 / 274｜RE146
- ZoteroKey: HASHH23Z
- 相关性等级: C
- 发表年份: 2024
- 作者: Michalak, A.; Behara, S.; Munnangi, M.
- 标题: Reinvestigation of Na5GdSi4O12: a potentially better solid electrolyte than sodium β alumina for solid-state sodium batteries
- 期刊: ACS Applied Materials & Interfaces
- DOI: 10.1021/acsami.3c16153
- 摘要: Developing high-performing solid electrolytes that could replace flammable organic liquid electrolytes is vital in designing safer solid-state batteries. Among the sodium-ion (Na+) conducting solid electrolytes, Na-β″-alumina (BASE) is highly regarded for its employment in solid-state battery applications due to its high ionic conductivity and electrochemical stability. BASE has long been employed in commercial Na-NiCl<inf>2</inf> and Na-S batteries. However, the synthesis of highly conductive BASE is energy-intensive, involving elevated temperatures for sintering and the incorporation of stabilizing additives. Additionally, BASE is highly sensitive to humidity, which limits its applications. Hence, there is an intense search to identify suitable high-performing solid electrolytes that could replace BASE. In this context, we reinvestigated Na<inf>5</inf>GdSi<inf>4</inf>O<inf>12</inf> (NGS) and demonstrated that phase pure NGS could be synthesized by a simple solid-state reaction. Beyond a high ionic conductivity of 1.9 × 10-3 S cm-1 at 30 °C (1.5 × 10-3 S cm-1 for BASE), NGS exhibited high chemical as well as electrochemical stability, lower interfacial resistance, lower deposition and stripping potential, and higher short-circuiting current, designating NGS as a better solid electrolyte than BASE. © 2024 The Authors. Published by American Chemical Society.

### 总序号 147 / 274｜RE147
- ZoteroKey: UGL7DERF
- 相关性等级: C
- 发表年份: 2023
- 作者: Mills, A.; Tsai, W.-Y.; Brahmbhatt, T.; Self, E.C.; Armstrong, B.L.; Hallinan, D.T.; Nanda, J.; Yang, G.
- 标题: Navigating the complexities of solvent and binder selection for solution processing of sulfide solid-state electrolytes
- 期刊: MRS Communications
- DOI: 10.1557/s43579-023-00423-5
- 摘要: We introduce a paradigm of solvent and binder selection for solution-processing Li<inf>6</inf>PS<inf>5</inf>Cl solid-state electrolyte particles based on Hansen solubility parameters. Treatment of the Li<inf>6</inf>PS<inf>5</inf>Cl in selected solvents results in particle morphological change, but crystallographic structure remains intact. Although solution processing reduced the Li<inf>6</inf>PS<inf>5</inf>Cl ionic conductivity, it promotes interfacial stability by alleviating reduction of the solid electrolyte in contact with Li metal. These findings have the potential to enhance the stability, structural integrity, and performance of sulfide solid-state electrolytes in practical applications. Graphical Abstract: [Figure not available: see fulltext.]. © 2023, The Author(s), under exclusive licence to The Materials Research Society.

### 总序号 148 / 274｜RE148
- ZoteroKey: 4WADFQL6
- 相关性等级: D
- 发表年份: 2025
- 作者: More, A.; Ebmeyer, W.; Dholabhai, P.P.
- 标题: Mechanisms for oxygen vacancy defect migration in SrTiO3/NiO heterostructures: effect of interface layer chemistry and misfit dislocation structure
- 期刊: Journal of Applied Physics
- DOI: 10.1063/5.0283278
- 摘要: Perovskite-based oxide heterostructures display promising properties resulting from interface phenomena, making them good candidates for next-generation solid oxide fuel cell electrolytes. Among the different features exhibited by these interfaces, misfit dislocations play an important role in influencing ionic transport, yet their role remains poorly understood, a phenomenon also observed in rock salt-perovskite interfaces. In SrTiO<inf>3</inf>/NiO heterostructures, we investigate oxygen vacancy migration near misfit dislocations using atomistic simulations in conjunction with a high-throughput nudged elastic band-based framework. By comprehensively mapping activation energy barriers across different interfacial chemistries and asymmetric structural features, we explore how the dislocation structure, which is dependent on the local interfacial chemistry, modulates oxygen vacancy migration. This study aims to shed light on the role of dopants, oxygen vacancies, interfacial chemistry, and extended defects in shaping ionic migration at the atomic scale. Misfit dislocations are often considered thermodynamic sinks for oxygen vacancies, oftentimes hindering ionic conductivity at such interfaces. We report dynamic behavior at interfaces that is largely dependent on the local coordination environment, challenging this conventional perspective. The study attempts to bridge the crucial gap in understanding interface-governed ion transport mechanisms in complex oxide heterostructures. © 2025 Author(s).

### 总序号 149 / 274｜RE149
- ZoteroKey: BBXYEVWR
- 相关性等级: A
- 发表年份: 2021
- 作者: Nakayama, K.; Tanibata, N.; Takeda, H.; Kobayashi, R.; Nakayama, M.; Watanabe, N.
- 标题: Molecular dynamics simulation of Li-ion conduction at grain boundaries in NaSiCON-type LiZr2(PO4)3 solid electrolytes
- 期刊: Journal of Physical Chemistry C
- DOI: 10.1021/acs.jpcc.1c07314
- 摘要: Na superionic conductor-type LiZr<inf>2</inf>(PO<inf>4</inf>)<inf>3</inf> (LZP)-related materials are considered promising solid electrolytes that can assist in realizing rechargeable all-solid-state Li-ion batteries with high Li-ion conductivity and electrochemical stability. However, the grain boundary (GB) resistance considerably reduces the total Li-ion conductivity of the sintered polycrystalline body, which is observed in LZP and several other Li-ion conductive oxides. In this regard, the rational design of solid-solid interfaces is known to improve the ionic conductivity. Therefore, examining the ion conduction mechanism at GBs is important from the viewpoints of practical usability and elucidation of the fundamental knowledge on dynamics in crystalline solids. In this study, 32 GB models were constructed, consisting of various Miller indices and terminations, and the corresponding GB Li-ion conductivities were evaluated using molecular dynamics simulations with density functional theory-derived force-field parameters. A few of the GB models exhibited improved Li-ion conductivities compared to the bulk ionic conductivity. Machine learning analysis using descriptors derived from interfacial structure characteristics suggested that the size of cavities around the original Li 6b sites significantly affected the GB ionic conductivity, which could enable the rational design of GB structures. © 2021 The Authors. Published by American Chemical Society

### 总序号 150 / 274｜RE150
- ZoteroKey: 8PZ3F7ZC
- 相关性等级: A
- 发表年份: 2022
- 作者: Nakayama, M.; Nakayama, K.; Harada, M.; Tanibata, N.; Takeda, H.; Noda, Y.; Kobayashi, R.; Karasuyama, M.; Takeuchi, I.; Kotobuki, M.
- 标题: Na superionic conductor-type LiZr2(PO4)3 as a promising solid electrolyte for use in all-solid-state Li metal batteries
- 期刊: Chemical Communications
- DOI: 10.1039/d2cc01526a
- 摘要: All-solid-state Li-ion batteries are of considerable interest as safer alternatives to Li-ion batteries containing flammable organic electrolytes. To date, however, achieving sufficient charging and discharging rates, in addition to capacity, at room temperature using these all-solid-state batteries has been challenging. To overcome these issues, material simulations and informatics investigations of a relatively new Na superionic conductor (NASICON)-type LiZr<inf>2</inf>(PO<inf>4</inf>)<inf>3</inf> (LZP) electrolyte were conducted to elucidate its characteristics and material functions. The following thermodynamic and/or kinetic properties of NASICON-type Li-ion conductive oxides were investigated with respect to the crystal structure mainly using material simulation and informatics approaches: (1) the electrochemical stabilities of LZP materials with respect to Li metal and (2) Li-ion conductivities in the bulk and at the grain boundaries. An efficient materials informatics search method was employed to optimise the material functions of the LZP electrolyte via Bayesian optimisation. This study should promote the application of LZP in all-solid-state batteries for use in technologies such as mobile devices and electric vehicles and enable more complex composition and process control. © 2022 The Royal Society of Chemistry.

### 总序号 151 / 274｜RE151
- ZoteroKey: E9RC3J4U
- 相关性等级: D
- 发表年份: 2020
- 作者: Nie, J.; Yuan, L.; Wen, W.; Duan, R.; Shi, B.; Zhao, Z.
- 标题: Communication-independent power balance control for solid state transformer interfaced multiple power conversion systems
- 期刊: IEEE Transactions on Power Electronics
- DOI: 10.1109/TPEL.2019.2936109
- 摘要: A coordinated power balance control strategy independent of communication is proposed in this article, which includes autonomous modes transition control methods for photovoltaic converter, battery energy storage system and their cooperation with solid state transformer. The synthesized multiple power conversion systems contain an internal dc point-of-common coupling (PCC) and an external ac PCC, which form a dc microgrid and an ac microgrid, respectively. In grid-connected mode, the system is able to operate in power regulation pattern corresponding to grid-side response, or secondary dc bus voltage regulation pattern corresponding to local loads response, and switch between them on demand. Grid-connected and islanded/standalone modes can be transferred seamlessly, without the need of control structure reconfiguration through communication links. Moreover, control-related real-time communication is no longer necessary in this scheme, thus improving the reliability and reducing the total costs accordingly. Experimental results are provided to validate the effectiveness of the proposed control scheme. © 1986-2012 IEEE.

### 总序号 152 / 274｜RE152
- ZoteroKey: QT4KDZ47
- 相关性等级: B
- 发表年份: 2025
- 作者: Niu, Z.; Zhou, Z.; Perrenot, P.; Villevieille, C.; Zhao, W.; Cai, Q.; Pinfield, V.J.; Wang, Y.
- 标题: Seeing the middle: reconstructing 3D internal electrode microstructures from low-resolution surfaces with generative diffusion artificial intelligence
- 期刊: Small Science
- DOI: 10.1002/smsc.202500414
- 摘要: Characterizing the 3D complex energy materials interface is critical to understand the correlative relationship between performance, degradation, and structures. Unfortunately, the resolution of microscopy and image acquisition speed are limited by the nature of the hardware, causing high-throughput characterization of energy materials to be prohibitive. Herein, REMind, a generative diffusion artificial intelligence model for fast and accurate reconstruction of electrode microstructures via focused ion beam-scanning electron microscopy, is presented. REMind can generate high-resolution internal microstructures between two low-resolution surfaces after training on sufficient high-resolution microstructures, enabling larger milling thickness between slices while keeping high-fidelity imaging. REMind is first demonstrated for reconstructing solid oxide fuel cell (SOFC) anode microstructures. REMind resolves relevant multi-scale structures with low pixel-wise reconstruction error (<10%) and quantifies the generated uncertainty by calculating the generated entropy. Additionally, a multi-scale multi-physics SOFC model is employed to further quantify the reconstructed error regarding the electrochemical performance, i.e., operating current density versus overpotential. REMind shows good transferability, as proven by its ability to reconstruct other energy materials, including catalyst layers of proton exchange membrane fuel cells and solid-state battery composite electrodes, demonstrating the potential for REMind to be used as a general-purpose platform for broad development of energy technology. © 2025 The Author(s). Small Science published by Wiley-VCH GmbH.

### 总序号 153 / 274｜RE153
- ZoteroKey: VLIPMQ6G
- 相关性等级: B
- 发表年份: 2021
- 作者: Nolan, A.M.; Wachsman, E.D.; Mo, Y.
- 标题: Computation-guided discovery of coating materials to stabilize the interface between lithium garnet solid electrolyte and high-energy cathodes for all-solid-state lithium batteries
- 期刊: Energy Storage Materials
- DOI: 10.1016/j.ensm.2021.06.027
- 摘要: All-solid-state batteries with a lithium metal anode, enabled by lithium garnet solid electrolytes such as Li<inf>7</inf>La<inf>3</inf>Zr<inf>2</inf>O<inf>12</inf> (LLZO), are a promising next-generation energy-storage technology. The further development of all-solid-state battery requires the integration of high-energy cathodes such as LiNi<inf>1-x-y</inf>Mn<inf>x</inf>Co<inf>y</inf>O<inf>2</inf> (NMC) with the garnet solid electrolyte with stable and low-resistance interfaces, which requires a coating layer to stabilize the interface during high-temperature sintering and electrochemical cycling. In order to guide the future development of interfacial coatings, we perform high-throughput thermodynamic analyses based on first-principles computation to investigate the stability of LLZO garnet and high-energy NMC cathodes with a wide range of materials chemistries. Our study reveals the factors governing the materials stability with LLZO garnet and NMC cathodes, and identifies the mechanisms of good coating layers stable with LLZO and NMC. In addition to classifying known coating layers, our study provides detailed guiding charts and multiple new materials systems as promising coatings for stabilizing LLZO[sbnd]NMC interfaces to enable high-energy-density garnet-based all-solid-state batteries. Our demonstrated computation scheme and high-throughput analyses are generally applicable to investigate and screen coating materials for stabilizing interfaces in energy-related applications. © 2021 Elsevier B.V.

### 总序号 154 / 274｜RE154
- ZoteroKey: UJIJI2F4
- 相关性等级: D
- 发表年份: 2022
- 作者: Onen, M.; Li, J.; Yildiz, B.; del Alamo, J.A.
- 标题: Dynamics of PSG-based nanosecond protonic programmable resistors for analog deep learning
- 期刊: 
- DOI: 10.1109/IEDM45625.2022.10019365
- 摘要: We study the dynamics of a new class of three-terminal programmable resistors based on proton intercalation into a metal oxide channel using PSG as electrolyte for energy-efficient analog deep-learning hardware accelerators. These CMOS- and BEOL-compatible nanoscale devices exhibit excellent characteristics in terms of high operation speed (5 ns/pulse), high energy efficiency (fJ/pulse), many (1000) nonvolatile conductance states across a large dynamic range (10×), linear and symmetric modulation, and high endurance [1]. This work presents the first real-time study of the dynamics of these devices evidencing impulse-like non-volatile conductance modulation with nanosecond-range pulses without any visible equilibration dynamics. Our study also reveals that the bottleneck to channel conductance modulation is proton transfer across the PSG/WO3 interface and not proton transport across the PSG. © 2022 IEEE.

### 总序号 155 / 274｜RE155
- ZoteroKey: YH6YU432
- 相关性等级: A
- 发表年份: 2024
- 作者: Ou, Y.; Ikeda, Y.; Scholz, L.; Divinski, S.; Fritzen, F.; Grabowski, B.
- 标题: Atomistic modeling of bulk and grain boundary diffusion in solid electrolyte Li6PS5Cl using machine-learning interatomic potentials
- 期刊: Physical Review Materials
- DOI: 10.1103/PhysRevMaterials.8.115407
- 摘要: Li<inf>6</inf>PS<inf>5</inf>Cl is a promising candidate for the solid electrolyte in all-solid-state Li-ion batteries due to its high ionic conductivity. In applications, this material is in a polycrystalline state with grain boundaries (GBs) that can affect ionic conductivity. While atomistic modeling provides valuable information on the impact of GBs on Li diffusion, such studies face either high computational cost (when using ab initio methods) or accuracy limitations (when using classical potentials) as challenges. Here, we develop a quality-level-based active learning scheme for efficient and systematic development of ab initio-based machine-learning interatomic potentials, specifically moment tensor potentials (MTPs), for large-scale, long-time, and high-accuracy simulations of complex atomic structures and diffusion mechanisms as encountered in solid electrolytes. Based on this scheme, we obtain MTPs for Li<inf>6</inf>PS<inf>5</inf>Cl and investigate two tilt GBs, ς3(11¯2)[110] and ς3(1¯11)[110], and one twist GB, ς5(001)[001]. All three GBs exhibit low formation energies of less than 20 meV/Å2, indicating their high stability in polycrystalline Li6PS5Cl. Using the MTPs, diffusion coefficients of the anion-ordered and anion-disordered bulk, as well as the three GBs, are obtained from molecular dynamics simulations of atomistic models with more than 16000 atoms for 5 ns. At 300 K, the GB diffusion coefficients fall between the ones of the anion-ordered bulk structure (1.2×10-9cm2/s, corresponding to ionic conductivity about 0.2 mS/cm) and the anion-disordered bulk structure (50% Cl/S-anion disorder; 2.2×10-7cm2/s, about 29.8 mS/cm) of Li<inf>6</inf>PS<inf>5</inf>Cl. Experimental data fall between the Arrhenius-extrapolated diffusion coefficients of the investigated atomic structures, supporting our quantitative in silico predictions. © 2024 American Physical Society.

### 总序号 156 / 274｜RE156
- ZoteroKey: I8R58TLH
- 相关性等级: D
- 发表年份: 2008
- 作者: Pal, S.; Kim, M.J.; Choo, J.; Kang, S.H.; Lee, K.-H.; Song, J.M.
- 标题: Quantitation of ultraviolet-induced single-strand breaks using oligonucleotide chip
- 期刊: Analytica Chimica Acta
- DOI: 10.1016/j.aca.2008.05.069
- 摘要: A simple, accurate and robust methodology was established for the direct quantification of ultraviolet (UV)-induced single-strand break (SSB) using oligonucleotide chip. Oligonucleotide chips were fabricated by covalently anchoring the fluorescent-labeled ssDNAs onto silicon dioxide chip surfaces. Assuming that the possibility of more than one UV-induced SSB to be generated in a small oligonucleotide is extremely low, SSB formation was investigated quantifying the endpoint probe density by fluorescence measurement upon UV irradiation. The SSB yields obtained based on the highly sensitive laser-induced fluorometric determination of fluorophore-labeled oligonucleotides were found to coincide well with that predicted from a theoretical extrapolation of the results obtained for plasmid DNAs using conventional agarose gel electrophoresis. The developed method has the potential to serve as a high throughput, sample-thrifty, and time saving tool to realize more realistic, and direct quantification of radiation and chemical-induced strand breaks. It will be especially useful for determining the frequency of SSBs or lesions convertible to SSBs by specific cleaving reagents or enzymes. © 2008 Elsevier B.V. All rights reserved.

### 总序号 157 / 274｜RE157
- ZoteroKey: VGGCQU7S
- 相关性等级: C
- 发表年份: 2025
- 作者: Pan, J.; Shu, T.; Zhang, Y.; Qiu, X.
- 标题: Development and applications of polymer electrolytes in flexible solid-state energy storage devices
- 期刊: Journal of the Electrochemical Society
- DOI: 10.1149/1945-7111/ae08ee
- 摘要: Against the backdrop of swiftly evolving flexible electronics and wearable device technologies, polymer electrolytes are increasingly recognized as pivotal materials for safe and high-performance solid-state battery systems. This review systematically summarizes the recent progress in solvent-free polymer electrolytes, gel polymer electrolytes, and composite polymer electrolytes, focusing on their ion conduction mechanisms, performance optimization strategies, and applications in flexible energy storage systems. The unique advantages of polymer electrolytes, such as high safety, flexibility, and processability, are highlighted, along with critical challenges in ionic conductivity, mechanical strength, and interface compatibility. Emerging applications in supercapacitors, wearable electronics, and medical devices are discussed, emphasizing the importance of multi-scale structural design and interdisciplinary innovation. Future perspectives include the integration of dynamic bionic design, in situ characterization, 3D printing, and artificial intelligence-driven material screening to address current bottlenecks, paving the way for next-generation flexible energy storage technologies. © 2025 The Electrochemical Society (“ECS”). Published on behalf of ECS by IOP Publishing Limited. All rights, including for text and data mining, AI training, and similar technologies, are reserved.

### 总序号 158 / 274｜RE158
- ZoteroKey: 69D7BBJ5
- 相关性等级: D
- 发表年份: 2025
- 作者: Pandey, H.; Gupta, N.K.; Ghosh, S.K.
- 标题: Thermo-structural optimization of air-cooling battery thermoregulation system using surrogate modelling and NSGA-II
- 期刊: Thermal Science and Engineering Progress
- DOI: 10.1016/j.tsep.2025.103270
- 摘要: The present work investigates an efficient air-cooling system based on simultaneous thermo-structural optimization using numerical and surrogate-based evolutionary modelling techniques. The electro-thermal model of a lithium titanate oxide battery has been coupled with the dynamics model of an electric vehicle subjected to a realistic drive cycle. Multi-objective optimization of thermo-structural parameters has been carried out using NSGA-II considering average battery temperature, temperature gradient, pressure loss, and packaging efficiency as the performance parameters. Natural convection cooling proved inadequate for battery thermal management as the average battery temperature exceeded 45 °C at the end of the simulated drive cycle. Polynomial-based regression equations were formulated using response surface methodology with an R2 value exceeding 0.966 for reliable prediction of the performance parameters. The optimized air-cooling system achieved an average battery temperature of 38.37 °C, a temperature gradient of 4.77 °C, a pressure loss of 12.08 Pa, and a packaging efficiency of 62.41 %. The proposed air-cooling system resulted in a reduction of about 16.4 % in the average battery temperature and 14.57 % in the maximum battery temperature relative to the natural convection cooling of the battery pack. The present study proposes coupling surrogate and genetic evolutionary models to optimize the thermo-structural parameters of the battery thermoregulation system while considering the dynamic power requirements of electric vehicles. © 2025 Elsevier Ltd

### 总序号 159 / 274｜RE159
- ZoteroKey: HXL6ZDIM
- 相关性等级: A
- 发表年份: 2024
- 作者: Parejiya, A.; Dixit, M.; Essehli, R.; Amin, R.; Belharouak, I.
- 标题: Unleashing the potential of NASICON materials for solid-state batteries
- 期刊: JOM
- DOI: 10.1007/s11837-023-06291-7
- 摘要: Solid-state batteries (SSBs) represent a transformative technology with the potential to redefine energy storage in various applications, including portable electronics, electric vehicles, and renewable energy systems. However, the intricate interplay of materials and interfaces within SSBs poses significant challenges in realizing their full potential. In this perspective, we highlight the potential of integration of NASICON (Sodium Superionic Conductor) materials into SSB architectures to address compatibility issues and enhance overall performance. We also showcase that, by employing machine learning techniques and a data-driven approach, structure-function relationships governing NASICON materials’ ionic conductivity can be perceived. This eliminates the need for computationally intensive first-principles calculations and offers insights into the mechanism of improving ion transport. Our findings highlight the promise of NASICON-type materials in overcoming chemical, mechanical, and electrochemical disparities at interfaces and interphases, offering a promising path forward for the development of high-performance SSBs. © The Minerals, Metals & Materials Society 2023.

### 总序号 160 / 274｜RE160
- ZoteroKey: N5K4RLGL
- 相关性等级: D
- 发表年份: 2021
- 作者: Pathi, B.R.; Jena, S.; Panda, M.
- 标题: Evaluation of microstructural properties in sand–sulphur–bitumen (SSB) mixes
- 期刊: Road Materials and Pavement Design
- DOI: 10.1080/14680629.2019.1642945
- 摘要: The sand–sulphur–bitumen (SSB) mixes may prove to be a promising solution for locations where sands are available in plenty while natural stone resources are scanty. This paper is an attempt to study the microstructural characteristics of SSB mixes which normally have much higher air void content as compared with the conventional bituminous mixes. In this paper, the air void characteristics of SSB mixes were studied with the help of X-Ray micro computed tomography coupled with high-end image processing tools. Two methods namely flux-based algorithm and pore centroid method were implemented for the determination of tortuosity, which is linked to microstructural characteristics of the mixes. An expression for the prediction of tortuosity was developed to establish a relationship between various air void characteristics and tortuosity. Seventeen different types of SSB mix specimens having variable air void contents were prepared and their air void characteristics were considered for model development using Artificial Neural Network. Sensitivity analysis of the resulting model indicated the significance of each microstructural property related to tortuosity. It was observed that the connected air voids and specific surface have significant influences on tortuosity of the SSB mixes. © 2019 Informa UK Limited, trading as Taylor & Francis Group.

### 总序号 161 / 274｜RE161
- ZoteroKey: LIUSRTRR
- 相关性等级: B
- 发表年份: 2020
- 作者: Paul, T.
- 标题: Modeling of the impedance data of gadolinia doped ceria based actuators: a distribution function of relaxation times and machine learning approach
- 期刊: Journal of Physics D: Applied Physics
- DOI: 10.1088/1361-6463/ab9c68
- 摘要: Gadolinia-doped ceria is one of the most extensively examined oxide ion conductors to exhibit large nonclassical electrostriction. The electromechanical response depends on the grain and grain boundaries which can be probed using electrochemical impedance spectroscopy. In this study, we have modeled the impedance spectra from buckled and free standing gadolinia doped ceria (Gd0.2Ce0.8O1.9) membrane in Al/Ti/Gd0.2Ce0.8O1.9/Ti/Al electromechanical device, at different AC excitation voltages (2, 4, 6, 8 and 10 V), and starting from room temperature to 100 °C. The analysis of impedance spectrum is commonly done by equivalent circuit modeling to obtain the resistors (R) and capacitors (C). However, to overcome the inherent problems like non-uniqueness, over fitting, presently different approaches have been chosen such as impedance spectroscopy genetic programming (ISGP) and artificial neural networks (ANNs). ISGP finds an analytic form of the distribution function of relaxation times (DFRTs) using impedance spectra. The DFRT analysis reveals that the grain boundary capacitance for the membrane ∼10-8-10-9 F decreases with increasing temperature and excitation voltages. Besides, neural networks, which are optimized by Bayesian regularization, simulate both the real and imaginary parts of impedance following the pattern of experimental data up to several Hz. The DFRT analysis on this simulated impedance data shows an effect of grain boundaries. Indeed, ANNs as optimized by Levenberg-Marquardt method, can estimate the R and C's for present system with maximum relative errors of 24% and 22%, respectively. © 2020 IOP Publishing Ltd.

### 总序号 162 / 274｜RE162
- ZoteroKey: M9FH5E83
- 相关性等级: B
- 发表年份: 2018
- 作者: Paul, T.; Ghosh, A.
- 标题: Structure and electrical conductivity of Ta doped La 2 Mo 2 O 9 oxide ion conductors
- 期刊: Journal of Applied Physics
- DOI: 10.1063/1.5051086
- 摘要: In this work, we have investigated the crystal structure, thermal, vibrational, microstructural, and electrical properties of Ta doped La <inf>2</inf> Mo <inf>2</inf> O <inf>9</inf> oxide ion conductors. The Rietveld refinements on the X-ray diffraction patterns confirm the α phase similar to that of undoped La <inf>2</inf> Mo <inf>2</inf> O <inf>9</inf> at room temperature. α → β phase transition is confirmed by the differential scanning calorimetry analysis. The microcrystalline samples have grain sizes ∼10 μm along with well-defined grain boundaries. The infrared and Raman spectra mainly consist of MoO <inf>4</inf> bands. The electrical conductivity of the highly dense pellets was analyzed by the impedance spectroscopy genetic programming method coupled with distribution function of relaxation times (DFRTs). Each DFRT consists of three main peaks conferring bulk, ionic, and electronic contributions of the grain boundary. The higher oxide ion conductivity in the β phase is identified due to the electronic contribution of the grain boundary for the samples. The capacitance for bulk and ionic parts of the grain boundary are almost temperature independent, whereas the electronic contribution varies turbulently. The incorporation reaction suggests that the sample with 5 wt. % Ta has the maximum oxide ion conductivity, which is further verified by the resistances obtained from the DFRT analysis. © 2018 Author(s).

### 总序号 163 / 274｜RE163
- ZoteroKey: U8HDWFFV
- 相关性等级: B
- 发表年份: 2021
- 作者: Paul, T.; Tsur, Y.
- 标题: Influence of isovalent ‘w’ substitutions on the structure and electrical properties of la2mo2o9 electrolyte for intermediate-temperature solid oxide fuel cells
- 期刊: Ceramics
- DOI: 10.3390/ceramics4030037
- 摘要: Lanthanum molybdenum oxide (La<inf>2</inf>Mo<inf>2</inf>O<inf>9</inf>, LAMOX)-based ion conductors have been used as potential electrolytes for solid oxide fuel cells. The parent compound La<inf>2</inf>Mo<inf>2</inf>O<inf>9</inf> undergoes a structural phase transition from monoclinic (P2<inf>1</inf> ) to cubic (P2<inf>1</inf>3) at 580◦C, with an enhancement in oxide ion conductivity. The cubic phase is of interest because it is beneficial for oxide ion conduction. In search of alternative candidates with a similar structure that might have a stable cubic phase at lower temperatures, we have studied the variations of the crystal structure and ionic conductivity for 25, 50, 62.5 and 75 mol% W substitutions at the Mo site using high-temperature X-ray diffraction, dilatometry, and impedance spectroscopy. Highly dense ceramic samples have been synthesized by solid-state reaction in a two-step sintering process. Low-angle X-ray diffraction and Rietveld refinement confirm the stabilization of the cubic phase for all compounds in the entire temperature range considered. The substitutions of W at the Mo site produce a decrement in the lattice parameter. The thermal expansion coefficients in the high-temperature range of the W-substituted ceramics, as determined by dilatometry, are much higher than that of the unmodified sample. The impedance spectra have been modeled using a modified genetic algorithm within 300–600◦C. A distribution function of the relaxation times is obtained, and the contributions of ohmic drop, grains and grain boundaries to the conductivity have been identified. Overall, our investigation provides information about cationic substitution and insights into the understanding of oxide ion conductivity in LAMOX-based compounds for developing solid oxide fuel cells. © 2021 by the authors. Licensee MDPI, Basel, Switzerland.

### 总序号 164 / 274｜RE164
- ZoteroKey: WRDTEMHG
- 相关性等级: B
- 发表年份: 2018
- 作者: Paul, T.; Tsur, Y.
- 标题: Effect of isovalent doping on grain boundary conductivity for La2Mo2O9 oxide ion conductor: a distribution function of relaxation times approach
- 期刊: Solid State Ionics
- DOI: 10.1016/j.ssi.2018.05.011
- 摘要: In this work we have studied the effect of grain boundary space charge on oxide ion conductivity of La<inf>2−x</inf>Er<inf>x</inf>Mo<inf>2</inf>O<inf>9</inf> (0.05 ≤ x ≤ 0.25) ionic conductors. Microstructure is studied by scanning electron microscopy and high resolution transmission electron microscopy. Impedance spectra are analyzed in the frame work of impedance spectroscopy genetic programming method. A distribution function of relaxation times model is obtained, which is comprised of two peaks and correlated with the contribution from grain and grain boundary conductivities. The activation energies obtained for both grain and grain boundary conductivities confirm thermally activated hopping of oxygen. Theoretical analysis is carried out to estimate the grain boundary space charge potential at different temperatures for all compositions. The depletion of oxygen vacancies in the space charge layer is also determined. Despite the fact that Er is an isovalent dopant, both the space charge potential and oxygen vacancies are found to be composition dependent. The increase in space charge potential is related to decrease in grain boundary conductivity. © 2018 Elsevier B.V.

### 总序号 165 / 274｜RE165
- ZoteroKey: RCVNX8QA
- 相关性等级: B
- 发表年份: 2019
- 作者: Paul, T.; Yavo, N.; Lubomirsky, I.; Tsur, Y.
- 标题: Determination of grain boundary conductivity using distribution function of relaxation times (DFRT) analysis at room temperature in 10 mol% Gd doped ceria: a non-classical electrostrictor
- 期刊: Solid State Ionics
- DOI: 10.1016/j.ssi.2018.12.013
- 摘要: The electrical conductivity of Ce<inf>0.90</inf>Gd<inf>0.10</inf>O<inf>1.95</inf> oxide ion conductor is studied, emphasizing distribution function of relaxation times (DFRT) analysis of impedance spectroscopy measurements. The corresponding powder has been prepared by co-precipitation method and sintered at 1300 °C. The formation of the fluorite phase is confirmed by X-ray diffraction. The temperature dependence of ionic conductivity has been studied at different bias voltages. The impedance spectra are analysed by impedance spectroscopy genetic programming (ISGP) that finds an analytic form of the DFRT. Interestingly, both the grain and grain boundary conductivities can be identified at room temperature by analysing the DFRTs. At higher temperatures and higher bias voltages, the grain boundary diffusion process of oxygen ions is identified. Both the grain and grain boundary activation energies are bias independent. © 2018 Elsevier B.V.

### 总序号 166 / 274｜RE166
- ZoteroKey: UIYE3FXH
- 相关性等级: C
- 发表年份: 2024
- 作者: Pei, F.; Huang, Y.; Wu, L.; Zhou, S.; Kang, Q.; Lin, W.; Liao, Y.; Zhang, Y.; Huang, K.; Shen, Y.; Yuan, L.; Sun, S.-G.; Li, Z.; Huang, Y.
- 标题: Multisite crosslinked poly(ether-urethane)-based polymer electrolytes for high-voltage solid-state lithium metal batteries
- 期刊: Advanced Materials
- DOI: 10.1002/adma.202409269
- 摘要: Utilizing solid-state polymer electrolytes (SPEs) in high-voltage Li-metal batteries is a promising strategy for achieving high energy density and safety. However, the SPEs face the challenges such as undesirable mechanical strength, low ionic conductivity and incompatible high-voltage interface. Here, a novel crosslinked poly(ether-urethane)-based SPE with a molecular cross-linked structure is fabricated to create high-throughput Li+ transport pathway. The amino-modified Zr-porphyrin-based metal-organic frameworks (ZrMOF) are introduced as multisite cross-linking nodes and polymer chain extenders. The abundant ether/ketonic-oxygen and Lewis acid sites in the SPE achieve high Li+ conductivity (5.7 × 10−4 S cm−1 at 30 °C) and Li+ transference number (0.84). The interpenetrating cross-linked structure of SPE with robust mechanical strength results in a record cycle life of 8000 h in Li||Li symmetric cell. The high structural stability of ZrMOF and abundant electron-withdrawing urethane/ureido groups in the SPE with high oxidation potential (5.1 V) enables a discharge capacity of 182 mAh g−1 at 0.3 C over 500 cycles in a LiNi<inf>0.8</inf>Co<inf>0.1</inf>Mn<inf>0.1</inf>O<inf>2</inf>||Li cell. Remarkably, a high energy density of 446 Wh kg−1 in a 1.5-Ah pouch cell is obtained with high loading cathode (≈4 mAh cm−2), demonstrating a great prospect of the current SPE for practical application in solid-state, high-voltage Li-metal batteries. © 2024 Wiley-VCH GmbH.

### 总序号 167 / 274｜RE167
- ZoteroKey: 7BENYC6S
- 相关性等级: A
- 发表年份: 2024
- 作者: Peng, X.-L.; Xu, B.-X.
- 标题: Unraveling impacts of polycrystalline microstructures on ionic conductivity of ceramic electrolytes by computational homogenization and machine learning
- 期刊: Journal of Applied Physics
- DOI: 10.1063/5.0223138
- 摘要: The ionic conductivity at the grain boundaries (GBs) in oxide ceramics is typically several orders of magnitude lower than that within the grain interior. This detrimental GB effect is the main bottleneck for designing high-performance ceramic electrolytes intended for use in solid-state lithium-ion batteries, fuel cells, and electrolyzer cells. The macroscopic ionic conductivity in oxide ceramics is essentially governed by the underlying polycrystalline microstructures where GBs and grain morphology go hand in hand. This provides the possibility to enhance the ion conductivity by microstructure engineering. To this end, a thorough understanding of microstructure-property correlation is highly desirable. In this work, we investigate numerous polycrystalline microstructure samples with varying grain and grain boundary features. Their macroscopic ionic conductivities are numerically evaluated by the finite element homogenization method, whereby the GB resistance is explicitly regarded. The influence of different microstructural features on the effective ionic conductivity is systematically studied. The microstructure-property relationships are revealed. Additionally, a graph neural network-based machine learning model is constructed and trained. It can accurately predict the effective ionic conductivity for a given polycrystalline microstructure. This work provides crucial quantitative guidelines for optimizing the ionic conducting performance of oxide ceramics by tailoring microstructures. © 2024 Author(s).

### 总序号 168 / 274｜RE168
- ZoteroKey: SN4EY2PF
- 相关性等级: B
- 发表年份: 2025
- 作者: Philipp, M.C.J.; Kuhn, Y.; Latz, A.; Horstmann, B.
- 标题: Physics-based inverse modeling of battery degradation with bayesian methods
- 期刊: ChemSusChem
- DOI: 10.1002/cssc.202402336
- 摘要: To further improve lithium-ion batteries, a profound understanding of complex battery processes is crucial. Physical models offer understanding but are difficult to validate and parameterize. Therefore, automated machine-learning methods are necessary to evaluate models with experimental data. Bayesian methods, e.g., Expectation Propagation + Bayesian Optimization for Likelihood-Free Inference (EP-BOLFI), stand out as they capture uncertainties in models and data while granting meaningful parameterization. An important topic is prolonging battery lifetime, which is limited by degradation, such as the solid-electrolyte interphase (SEI) growth. As a case study, EP-BOLFI is applied to parametrize SEI growth models with synthetic and real degradation data. EP-BOLFI allows for incorporating human expertise in the form of suitable feature selection, which improves the parametrization. It is shown that even under impeded conditions, correct parameterization is achieved with reasonable uncertainty quantification, needing less computational effort than standard Markov Chain Monte Carlo methods. Additionally, the physically reliable summary statistics show if parameters are strongly correlated and not unambiguously identifiable. Further, Bayesian Alternately Subsampled Quadrature (BASQ) is investigated, which calculates model probabilities, to confirm electron diffusion as the best theoretical model to describe SEI growth during battery storage. © 2025 The Author(s). ChemSusChem published by Wiley-VCH GmbH.

### 总序号 169 / 274｜RE169
- ZoteroKey: S75QJT9I
- 相关性等级: C
- 发表年份: 2025
- 作者: Pshyk, O.V.; Zhuk, S.; Patidar, J.; Wieczorek, A.; Sharma, A.; Michler, J.; Cancellieri, C.; Stevanović, V.; Siol, S.
- 标题: Discovering stable amorphous ceramics: from computational prediction to thin-film synthesis
- 期刊: Advanced Materials
- DOI: 10.1002/adma.202501074
- 摘要: Amorphous materials offer unique functional characteristics, which are not observed in their crystalline counterparts making them invaluable for many applications in science and technology, such as electronic and optical devices, solid-state batteries, and protective coatings. However, finding compositions that are stable against crystallization and/or phase separation, and at the same time offer the needed functionality in the amorphous phase is still largely done by serendipity or trial-and-error. In this work, using yttrium tungsten nitride as a prototype, it is shown how computational random structure sampling provides a robust method to identify compositions that exhibit a highly corrugated potential energy surface with many narrow local minima, which are consequently hard to crystallize and remain stable in the amorphous phase. Synthesis experiments prove that the predicted nitride is readily synthesized in an amorphous phase with no detectable precipitates. High-throughput and conventional characterization of structural, physical, and functional properties of the discovered amorphous nitride compound reveal its attractive properties and possible application potential. The proposed workflow combining theory and experiment is broadly applicable to the discovery of a wide range of amorphous ceramic materials, paving the way for advanced amorphous materials for diverse emerging technologies. © 2025 Wiley-VCH GmbH.

### 总序号 170 / 274｜RE170
- ZoteroKey: EPWAGPC4
- 相关性等级: D
- 发表年份: 2025
- 作者: Qian, G.; Zhu, Z.; Sun, Y.; Zheng, Y.; Han, X.; Ouyang, M.
- 标题: Cross-capacity internal temperature estimation in lithium-ion batteries using multiple impedance features from the negative electrode
- 期刊: Applied Energy
- DOI: 10.1016/j.apenergy.2025.126259
- 摘要: The internal temperature (IT) of lithium-ion batteries (LIBs) is a critical parameter influencing their operational safety and reliability. Electrochemical impedance spectroscopy (EIS), as a non-destructive diagnostic method, shows a strong correlation with IT. However, conventional EIS measurements at a single frequency point are often affected by variations in the state of charge (SOC) and battery capacity, which limits their accuracy in IT estimation. To address this issue, a negative electrode (Neg) EIS acquisition method based on a reference electrode is proposed. The performance of raw and analyzed EIS features in IT estimation is systematically compared. A gradient boosting decision tree model is constructed, with EIS data from 1.7 Ah small-capacity battery used for training and data from 3.4 Ah large-capacity battery used for test, enabling generalized modeling across different capacities. The results demonstrate that IT estimation based on Neg EIS significantly outperforms that based on battery EIS. Notably, the prediction error of the solid electrolyte interphase (SEI) impedance features reduces by nearly 3 °C, and the minimum estimation error of the Neg impedance phase angle reaches 1.33 °C. This improvement is attributed to the selected feature frequencies falling within the SEI-responsive region of the Neg, which ensures high temperature sensitivity while effectively mitigating SOC interference. Furthermore, the optimized impedance phase angle feature is obtainable from a single frequency point (15.8 Hz), providing a feasible, efficient, and low-cost solution for real-time online IT monitoring in LIBs. © 2025 Elsevier Ltd

### 总序号 171 / 274｜RE171
- ZoteroKey: FC7H77WK
- 相关性等级: B
- 发表年份: 2021
- 作者: Ragone, M.; Yurkiv, V.; Ramasubramanian, A.; Kashir, B.; Mashayek, F.
- 标题: Data driven estimation of electric vehicle battery state-of-charge informed by automotive simulations and multi-physics modeling
- 期刊: Journal of Power Sources
- DOI: 10.1016/j.jpowsour.2020.229108
- 摘要: State-of-charge (SOC) estimation in a lithium-ion battery (LIB) is a crucial task of the battery management system (BMS) in battery electric vehicle (BEV) applications. In this work, we propose a modeling framework for SOC estimation using different machine learning (ML) methods, i.e. support vector regressor (SVR), artificial neural network (ANN), and long-short term memory (LSTM) network. The necessary training data have been developed using Matlab/Simulink automotive simulations of BEV, integrated with an electrochemical Comsol Multiphysics model of LIBs. The developed multi-physics model of BEV and LIBs operation allows to investigate the effect of driving conditions on the electrochemical and degradation (i.e., the solid electrolyte interphase – SEI – formation and decomposition) processes occurring inside batteries of different chemistries adopted in the Tesla S and Nissan Leaf BEVs. Our study remarks also the importance of taking into account the different components of BEV in the development of informative datasets, which are required for the implementation of learning algorithms for SOC evaluation. Thus, the proposed work establishes a basis for the generation of realistic training data based on simulations of BEV and LIBs dynamic response, which allows a more precise SOC estimation based on data-driven approaches. © 2020 Elsevier B.V.

### 总序号 172 / 274｜RE172
- ZoteroKey: KGTESK75
- 相关性等级: B
- 发表年份: 2025
- 作者: Raja, M.A.; Kim, W.; Kim, W.; Lim, S.H.; Kim, S.S.
- 标题: Computational micromechanics and machine learning-informed design of composite carbon fiber-based structural battery for multifunctional performance prediction
- 期刊: ACS Applied Materials & Interfaces
- DOI: 10.1021/acsami.4c19073
- 摘要: Integrating load-bearing and energy storage capabilities within a single material system, known as multifunctional structural batteries, holds immense promise for advancing structural energy storage technologies. These systems offer significant weight reduction and enhanced safety, but their commercialization is hindered by challenges due to vast unexplored design spaces and costly trial-and-error processes. In this work, we employ an experimentally validated computational framework to accelerate the design of carbon fiber (CF)-based structural batteries impregnated with solid polymer electrolyte (SPE). To analyze the mechanical behavior, a finite element analysis (FEA) model powered by computational micromechanics was used to investigate the CF/SPE interface and damage mechanisms to predict the macro-effective material properties. To preform accurate forecasts on energy storage, a data-driven machine learning approach based on artificial neural networks (ANN) was optimized via a Bayesian optimization algorithm to predict the structural battery’s future capacity. Furthermore, we validate the optimized ANN model in a rapid capacity degradation condition, showcasing the suitability of such algorithms for studying coupled multifunctional structures under mechanical and electrochemical loads, providing promising insights for optimizing the development of multifunctional composites. © 2025 The Authors. Published by American Chemical Society.

### 总序号 173 / 274｜RE173
- ZoteroKey: K47QUD9T
- 相关性等级: D
- 发表年份: 2025
- 作者: Reddy, S.; Gomes, C.
- 标题: Development of a simulation model to design lightning protection measures for an overhead railway traction system in South Africa
- 期刊: 
- DOI: 10.1109/APL65034.2025.11108795
- 摘要: An advanced external and internal Lightning Protection System (LPS) was developed and analyzed using MATLAB/Simulink for a 25 kV, 50 Hz electrified railway line between the coal mines of Richards Bay and the harbor, an area with extremely high lightning Ground Flash Density (GFD). The LPS aimed to prevent dielectric breakdown of insulating components and magnetic saturation of the traction transformer during direct and indirect lightning strikes. The study evaluated three lightning current injection points: the railway mast, overhead catenary conductor, and pantograph interface. The external LPS employed Extended Mast Terminals (EMTs), double-shielded down conductors, shield wires, and ground electrode networks to safely dissipate lightning-induced transients. Optimal EMT and shield wire elevations were determined using the Rolling Sphere Method (RSM) to maximize shielding effectiveness. Internally, the system used idealized Metal-Oxide Varistors (MOVs) at key points, the mast, conductor, and pantograph, to protect sensitive electrical components from overvoltages. Simulation results showed that without an LPS, lightning strikes could cause catastrophic dielectric failure and transformer saturation due to large transient overcurrents. With the LPS in place, MOVs successfully clamped these surges, mitigating harmful effects and ensuring system integrity. The framework proved scalable and adaptable for similar high-voltage railway systems in lightningprone regions, enhancing infrastructure resilience against severe electromagnetic disturbances. © 2025 IEEE.

### 总序号 174 / 274｜RE174
- ZoteroKey: QYQRMJNY
- 相关性等级: B
- 发表年份: 2023
- 作者: Ren, F.; Liang, Z.; Zhao, W.; Zuo, W.; Lin, M.; Wu, Y.; Yang, X.; Gong, Z.; Yang, Y.
- 标题: The nature and suppression strategies of interfacial reactions in all-solid-state batteries
- 期刊: Energy & Environmental Science
- DOI: 10.1039/d3ee00870c
- 摘要: Solid-state Li batteries are promising energy storage devices owing to their high safety and high theoretical energy density. However, the serious interfacial reaction between solid state electrolytes and cathodes deteriorates the battery performance, impeding the realization of long-term cyclability. The buried nature of the interphase layer presents a significant challenge in achieving a comprehensive understanding of the underlying interfacial reaction mechanisms. Herein, we systematically explore the interfacial reaction evolutions and interphase compositions and electronic properties between the popular oxide cathodes and sulfide solid electrolytes (SSEs). This includes analysis of the chemical and electrochemical reactions between cathodes/coatings and SSEs, as well as the electrochemical self-decomposition of SSEs by thermodynamic phase equilibrium analysis. We disclose that the driving force of the electrochemical reaction at the chemical potential of μ<inf>Li</inf> is much stronger than that of the chemical reaction, which dominates the interfacial reaction. Preventing the formation of an electronically conductive interphase is crucial in inhibiting the continuous interfacial degradation during long-term cycling, which can be achieved through the optimized combination of cathodes and SSEs, as well as the introduction of functional coatings between them. Based on these findings, the percentage of molar fraction (f) of electronically conductive species in the formed interphase is proposed as a key factor for indicating the interfacial stability for the first time. Furthermore, we propose a specific high-throughput screening scheme to filter the functional coating materials by comprehensively evaluating their functionality. The tiered screening identifies 48 coating materials with optimal properties. The work highlights the significant roles of rational coupling of the cathodes and SSEs, and optimizing interfacial coating materials for solid-state batteries. It opens new avenues for engineering an interphase with improved interfacial compatibility to realize long-term cyclability. © 2023 The Royal Society of Chemistry.

### 总序号 175 / 274｜RE175
- ZoteroKey: DYU5LUNG
- 相关性等级: B
- 发表年份: 2025
- 作者: Ren, F.; Wang, F.; Zhang, Y.; Wang, S.
- 标题: Interface degradation mechanisms between lithium metal and halide electrolytes and their suppression strategies
- 期刊: Kuei Suan Jen Hsueh Pao/Journal of the Chinese Ceramic Society
- DOI: 10.14062/j.issn.0454-5648.20250005
- 摘要: Introduction Conventional liquid electrolyte-based lithium-ion batteries have achieved a great commercial success. However, their energy density has theoretical limits, and safety concerns such as electrolyte leakage and thermal runaway remain. Replacing liquid electrolytes with inorganic, nonflammable solid electrolytes can significantly enhance battery safety and potentially enable the application of lithium metal anode in all-solid-state batteries (ASSBs), thereby further improving the energy density. Recent development on solid electrolyte materials has advanced rapidly, with significant improvements in ionic conductivity. Among them, halide electrolytes exhibit a high oxidative stability (i.e., ~4 V) and an excellent compatibility with high-voltage cathodes. However, cations (e.g., Zr4+, Al3+, In3+, Y3+) in the electrolyte reduce when halide electrolytes come into contact with lithium metal, forming metallic or alloy phases. These electronically conductive phases could cause continuous electrolyte decomposition, ultimately leading to battery failure. To improve interfacial stability, some strategies such as electrolyte doping, introducing interfacial buffer layers, and employing bilayer solid electrolyte structures are implemented to suppress interfacial reactions. However, the selection of buffer layer materials remains limited to a few commonly used compounds, and the degradation mechanisms at the lithium metal/halide electrolyte interface are still unclear in the atomic scale. This study was to employ theoretical calculations to systematically analyze the interfacial reaction between halide electrolytes and lithium metal, including the electronic conductivity of interfacial reaction products and the effects of volume changes. Methodes The reaction phase equilibria between two contacting solid materials could be constructed by the Pymatgen (Python Materials Genomics) module. Based on enthalpy data retrieved from the Materials Project (MP) database, the interfacial reaction energy was calculated to predict the thermodynamic stability of different materials. This approach is widely used to study the interfacial stability between electrolytes and electrodes in batteries. The fundamental principle is to conceptualize two contacting materials, A and B, as a pseudo-binary system: (Formula presented) where x is the mole fraction of component A. The total energy of the pseudo-binary interfacial system can be described as the sum of the energies of components A and B, each weighted by their respective mole fractions: (Formula presented) The interfacial reaction energy is described as the reaction energy of the pseudo-binary interfacial system minus the decomposition energies of components A and B: (Formula presented) where E<inf>eq, interface</inf> is the interfacial reaction energy of the pseudo-binary interfacial system; E<inf>D</inf>(c<inf>A</inf>) and E<inf>D</inf>(c<inf>B</inf>) are the decomposition energies of components A and B, respectively; E<inf>D</inf> can be obtained by searching the chemical space of all elements of the components and constructing the phase diagram. N is the total number of atoms involved in the reaction. The molar percentage of the electronically conductive phase in the interfacial products is calculated and used as a descriptor for the electronic conductivity of the interphase layer after constructing the reaction phase equilibrium between A and B. The higher the molar percentage is, the stronger the electronic conductivity of the interface layer will be. For interface reaction phase equilibrium: x<inf>A</inf> A+x<inf>B</inf>B → x<inf>C</inf>C+x<inf>D</inf>D+x<inf>E</inf>E +··· . The volume change rate V<inf>c</inf> induced by the interfacial reaction can be calculated by (Formula presented) where x is the stoichiometric number of different components in the phase equilibrium; v is the volume of the reactant and product per unit molecule. Results and discussion The properties of interphases formed between Li-metal and solid electrolyte play a crucial role in the performance of all-solid-state batteries (ASSBs). If the interphase layer exhibits a mixed electronic and ionic conductivity (MIEC), continuous electrolyte decomposition will occur during battery cycling, thus leading to an increased interfacial resistance and an accelerated performance degradation. The complex interfacial reactions generate various interphases, whose volumes may change relative to the reactants (lithium metal and electrolyte). If the interphase layer undergoes volume shrinkage, interfacial separation may occur, exacerbating the inhomogeneous distribution of the interfacial electric field and current. It promotes lithium dendrite nucleation and growth at the interface. The calculation results indicate that the CPP of the interphase layer between halide electrolytes and Li-metal exceeds 9%, leading to the formation of MIEC, which can accelerate electrolyte decomposition during cycling. In addition, the volume shrinkage of interfacial interphase layer (V<inf>c</inf> < –17.4%) can also further intensify interfacial separation and dendrite growth. Therefore, optimizing electrolyte composition to reduce interfacial reactivity as well as minimizing CPP and V<inf>c</inf> are critical for improving ASSB performance. Based on these interfacial reaction characteristics, selecting coating materials that effectively suppress interfacial reactivity, form a passivating interphase, and exhibit minimal volume changes can significantly enhance the interfacial stability between the Li-metal anode and the electrolyte. Conclusions Halide electrolytes exhibited an intrinsic thermodynamic instability with Li-metal, originating from the reduction of metal cations in the electrolyte into metallic and alloy phases, with a CPP ranging from 9% to 20%. The presence of these electronically conductive phases rendered the interphases layer a MEIC, leading to continuous reduction of the electrolyte during battery cycling. Also, the interfacial reaction between Li-metal and Li-MF (M = Zr, Nb, Al, Ga, In, Ge, Sn) resulted in interphase layer that underwent volume contraction, with a volume change rate ranging from –36.2% to –17.4%. This could lead to interface separation and the formation of local voids at the interface, which was experimentally confirmed. These phenomena significantly impacted Li-metal deposition and dendrite growth, further deteriorating the performance of Li-metal ASSBs. Based on the interfacial reaction characteristics between Li-metal and halide electrolytes (V<inf>c</inf> < –17.4%, CPP > 9%), high-throughput screening was performed to identify materials that could effectively passivate the interface and mitigate reaction-induced volume changes, thereby enhancing the performance of ASSBs. The screening identified binary materials like Li<inf>3N</inf> and Li<inf>3P,</inf> along with the ternary material Li<inf>9NS3.</inf> These materials were validated to enhance the stability of the Li-metal/electrolyte interface, confirming the scientific validity and effectiveness of the screening criteria. © 2025 Chinese Ceramic Society. All rights reserved.

### 总序号 176 / 274｜RE176
- ZoteroKey: 4PHDRVRS
- 相关性等级: A
- 发表年份: 2024
- 作者: Ren, F.; Wu, Y.; Zuo, W.; Zhao, W.; Pan, S.; Lin, H.; Yu, H.; Lin, J.; Lin, M.; Yao, X.; Brezesinski, T.; Gong, Z.; Yang, Y.
- 标题: Visualizing the SEI formation between lithium metal and solid-state electrolyte
- 期刊: Energy & Environmental Science
- DOI: 10.1039/d3ee03536k
- 摘要: The solid electrolyte interphase (SEI) is regarded as the most important factor affecting the durability of lithium-metal anode in all-solid-state batteries (ASSBs). Despite its significance, the nucleation and growth mechanism of SEI is not yet well understood. Here, we elucidate the thermodynamics and kinetics governing SEI formation at the Li|β-Li<inf>3</inf>PS<inf>4</inf> interface at the atomic scale via thermodynamic phase equilibrium analysis and machine-learning-potential-assisted molecular dynamics (MD) simulations. An accurate moment tensor potential using the machine-learning method is developed for a reactive model of Li|β-Li<inf>3</inf>PS<inf>4</inf>. This potential enabled us to perform large-scale MD simulations with the model size expanded to the experimental dimensions (∼40 nm) while maintaining the same level of accuracy as density functional theory calculations. The results reveal a four-stage evolution process at the Li|β-Li<inf>3</inf>PS<inf>4</inf> interface, namely (i) fast ion diffusion, (ii) nucleation, (iii) Li<inf>2</inf>S growth, and (iv) stabilization. Notably, we demonstrate that the SEI can be categorized into crystalline and amorphous regions. The simulated SEI thickness, structure, and composition closely match experimental findings, validating the accuracy of the MD simulations. We further disclose the significant impact of ion diffusion kinetic limitations on the phase formation and crystallization of interfacial products. Furthermore, we shed light on the detailed potential energy (PE) distribution of lithium along the direction perpendicular to the interface. This information is crucial for better understanding interfacial ion mobility. © 2024 The Royal Society of Chemistry.

### 总序号 177 / 274｜RE177
- ZoteroKey: 7TRFJZ6H
- 相关性等级: A
- 发表年份: 2022
- 作者: Ren, Y.; Zhang, K.; Zhou, Y.; Cao, Y.
- 标题: Phase-field simulation and machine learning study of the effects of elastic and plastic properties of electrodes and solid polymer electrolytes on the suppression of Li dendrite growth
- 期刊: ACS Applied Materials & Interfaces
- DOI: 10.1021/acsami.2c03000
- 摘要: Lithium (Li) dendrite growth in Li batteries is a long-standing problem, which causes critical safety concerns and severely limits the advancement of rechargeable Li batteries. Replacing a conventional liquid electrolyte with a solid electrolyte of high mechanical strength and rigidity has become a potential approach to inhibiting the Li dendrite growth. However, there still lacks an accurate understanding of the role of the mechanical properties of the metal electrode and the solid electrolyte in the Li dendrite growth. In this work, we develop a phase-field model coupled with the elastoplastic deformation to investigate the Li dendrite growth and its inhibition in the cell. Different mechanical properties, including the elastic modulus and the initial yield strength of both the metal electrode and the solid electrolyte, are explored to understand their independent roles in the inhibition of Li dendrite growth. High-throughput phase-field simulations are performed to establish a database of relationships between the aforementioned mechanical properties and the Li dendrite morphology, based on which a compressed-sensing machine learning model is trained to derive interpretable analytical correlations between the key material parameters and the dendrite morphology, as described by the dendrite length and area ratio. It is revealed that the Li dendrite can be effectively inhibited by electrolytes of high elastic moduli and initial yield strengths. Meanwhile, the role of the yield strength of the Li metal is also critical when the yield strength of the electrolyte becomes low. This work provides a fundamental understanding of the dendrite inhibition by mechanical suppression and demonstrates a computational data-driven methodology to potentially guide the electrode and electrolyte material selection for better inhibition of the dendrite growth. © 2022 American Chemical Society. All rights reserved.

### 总序号 178 / 274｜RE178
- ZoteroKey: 3D3H3V7B
- 相关性等级: D
- 发表年份: 2015
- 作者: Rodriguez-Rodriguez, J.R.; Torres-Jiménez, J.; Contreras-Aguilar, L.A.; Cabrera, N.
- 标题: Reactive current elimination in DC/DC DAB converters based on novel equivalents values modulation (EVM)
- 期刊: IEICE Electronics Express
- DOI: 10.1587/elex.12.20150197
- 摘要: Actually the Dual Active Bridge converter (DAB) is emerging as a key technology for applications in systems with DC-DC conversion stages, such as; electric vehicles, solid state transformers, batteries charge and DC grids interconnection. In this paper a novel modulation method for Dual Active Bridge (DAB) Converters, called Equivalents Values Modulation (EVM) is proposed. The main characteristic of EVM is the bidirectional transfer flow of active current without generating reactive currents or return currents, in both DC ports and in all operation range of the converter. This characteristic allows overcoming the actual limitations of the most significant modulation techniques for DAB converters as SPCS, DSPCS and Independent Surfaces, thus deriving the following advantages: 1) reduce the stress of current semiconductor devices, 2) minimizes peak to peak currents at the ports of DC converter and 3) reduces the RMS current in the transformer. The Laboratory experimental results, mathematical models and simulations show that the modulation method EVM, is the most suitable for controlling the power flow between the two ports of DC. © IEICE 2015.

### 总序号 179 / 274｜RE179
- ZoteroKey: KUPSPN3B
- 相关性等级: D
- 发表年份: 2022
- 作者: Rosbakh, S.; Pichler, M.; Poschlod, P.
- 标题: Machine-learning algorithms predict soil seed bank persistence from easily available traits
- 期刊: Applied Vegetation Science
- DOI: 10.1111/avsc.12660
- 摘要: Question: Soil seed banks (SSB), i.e. pools of viable seeds in the soil and on its surface, play a crucial role in plant biology and ecology. Information on seed persistence in soil is of great importance for fundamental and applied research, yet compiling data sets on this trait still requires enormous efforts. We asked whether the machine-learning (ML) approach could be used to infer and predict SSB properties of a regional flora based on easily available data. Location: Eighteen calcareous grasslands located along an elevational gradient of almost 2000 m in the Bavarian Alps, Germany. Methods: We compared a commonly used ML model (random forest) with a conventional model (linear regression model) as to their ability to predict SSB presence/absence and density using empirical data on SSB characteristics (environmental, seed traits and phylogenetic predictors). Further, we identified the most important determinants of seed persistence in soil for predicting qualitative and quantitative SSB characteristics using the ML approach. Results: We demonstrated that the ML model predicts SSB characteristics significantly better than the linear regression model. A single set of predictors (either environment, or seed traits, or phylogenetic eigenvectors) was sufficient for the ML model to achieve high performance in predicting SSB characteristics. Importantly, we established that a few widely available SSB predictors can achieve high predictive power in the ML approach, suggesting a high flexibility of the developed approach for use in various study systems. Conclusions: Our study provides a novel methodological approach that combines empirical knowledge on the determinants of SSB characteristics with a modern, flexible statistical approach based on ML. It clearly demonstrates that ML can be developed into a key tool to facilitate labor-intensive, costly and time-consuming functional trait research. © 2022 The Authors. Applied Vegetation Science published by John Wiley & Sons Ltd on behalf of International Association for Vegetation Science.

### 总序号 180 / 274｜RE180
- ZoteroKey: CJ89WKUQ
- 相关性等级: C
- 发表年份: 2025
- 作者: Ryu, M.; Park, S.-O.; Lim, S.; Lee, H.; Lee, J.H.; Lee, G.; Bae, K.Y.; Kim, J.Y.; Kong, Y.; Son, S.; Kang, K.; Park, J.H.
- 标题: Low-strain metal–organic framework negative electrode for stable all-solid-state batteries
- 期刊: Nature Communications
- DOI: 10.1038/s41467-025-64711-5
- 摘要: All-solid-state batteries face critical mechanical challenges, particularly when employing Li-metal, Si-based, or initially anode-free configurations, due to substantial volume changes of the negative electrode within rigid cell architectures during cycling. Such fluctuations generate considerable mechanical stress, which can lead to both bulk and interfacial degradation, posing serious risks to long-term stability. This problem is further amplified in stacked cell configurations, where mechanical integrity is critical. To address this, we investigate metal–organic frameworks as low-strain negative electrodes integrated with the argyrodite Li<inf>6</inf>PS<inf>5</inf>Cl<inf>0.5</inf>Br<inf>0.5</inf> solid electrolyte in sulfide-based all-solid-state batteries. Notably, the Co-based metal–organic framework containing a thiophenedicarboxylic acid linker exhibits high structural reversibility, retaining 82% of its capacity with only 1.04% volume change after 700 cycles at 30 °C (1.5 mA cm−2). Operando pressure and displacement analysis further confirm negligible mechanical strain during cell operation. Moreover, a pouch-type full cell maintains stable performance for 50 cycles at 30 °C under a low stack pressure of 5 MPa (0.5 mA cm−2), demonstrating the promise of metal–organic frameworks as low-strain electrodes for durable all-solid-state battery architectures. © The Author(s) 2025.

### 总序号 181 / 274｜RE181
- ZoteroKey: W5KM6L2X
- 相关性等级: B
- 发表年份: 2025
- 作者: Ryzhov, A.; Rajinovic, K.; Kuehnelt, H.; de Gennaro, M.
- 标题: Explainable real-time data driven method for battery electric model reconstruction via tensor train decomposition
- 期刊: Journal of Power Sources
- DOI: 10.1016/j.jpowsour.2024.235627
- 摘要: The global energy transition is based on renewable energy sources and batteries to store electrical energy. Efficient use of batteries requires accurate state estimation algorithms and proper control. In this paper, a data-driven method for estimating a battery dynamic model using a Tensor Train (TT) is designed and tested. The method intrinsic efficiency in handling high-dimensional data allows one to develop an algorithm, that can use a batch of observable variables to reconstruct a system dynamics with negligible computational costs and reliable accuracy, as well as without any preliminary characterization test data. Here, the method is applied to reconstruct a dynamic battery model from operational data and tested upon a solid state lithium-ion battery cell. Furthermore, the explanatory power of the method is demonstrated by extracting the open circuit voltage and the impedance in the form of a relaxation times distribution, as well as the activation energy related to temperature dependence, and its accuracy is further validated against the results of standard battery characterization tests. Due to intrinsic scalability and low computational costs, the method can become a part of AI-driven battery management systems, thus improving battery durability and safety, as well as helping to optimize time-consuming battery characterization tests. © 2024 Elsevier B.V.

### 总序号 182 / 274｜RE182
- ZoteroKey: 9L8XJLUN
- 相关性等级: C
- 发表年份: 2021
- 作者: Sacci, R.L.; Bennett, T.H.; Drews, A.R.; Anandan, V.; Kirkham, M.J.; Daemen, L.L.; Nanda, J.
- 标题: Phase evolution during lithium-indium halide superionic conductor dehydration
- 期刊: Journal of Materials Chemistry A
- DOI: 10.1039/d0ta10012a
- 摘要: Select rare-earth alkali halides have demonstrated high lithium ion conductivity. The conductivity appears to be related to the stability of the crystal phase, ordering of the lithium sublattice and the amount of residual H2O. Li3InCl6 can be synthesized from concentrated aqueous solution through controlled dehydration. Here, we track Li3InCl6 dehydration using a multimodal approach that combines thermogravimetric, spectroscopic, X-ray diffraction, and neutron scattering techniques. In situ X-ray diffraction suggests a single phase transition caused by dehydration, in disagreement with spectroscopic and thermodynamic measurements. Neutron scattering, being sensitive toward the H2O and Li sublattices, reveals multiple phase transitions. We show that the loss of the final trace H2O leads to strain and grain boundary formation. Thus, controlled dehydration may be a viable strategy for high-throughput processing for roll-to-roll manufacturing of REAH solid electrolytes. © 2021 The Royal Society of Chemistry.

### 总序号 183 / 274｜RE183
- ZoteroKey: L5R54SCU
- 相关性等级: B
- 发表年份: 2023
- 作者: Sang, J.; Tang, B.; Pan, K.; He, Y.-B.; Zhou, Z.
- 标题: Current status and enhancement strategies for all-solid-state lithium batteries
- 期刊: Accounts of Materials Research
- DOI: 10.1021/accountsmr.2c00229
- 摘要: All-solid-state lithium batteries have received considerable attention in recent years with the ever-growing demand for efficient and safe energy storage technologies. However, key issues remain unsolved and hinder full-scale commercialization of all-solid-state lithium batteries. Previously, most discussion only focused on how to achieve high energy density from the theoretical perspective. Herein, we analyze the real cases of different kinds of all-solid-state lithium batteries with high energy density to understand the current status, including all-solid-state lithium-ion batteries, all-solid-state lithium metal batteries, and all-solid-state lithium-sulfur batteries. First, we propose a general calculation method to visually compare the above battery systems partly due to no normative parameters for solid-state batteries. After then, we discuss and interpret the key parameters and current situation of all-solid-state lithium batteries. Through the summary and analysis of the frontier, one can find that, although some breakthrough has been made in energy density and areal capacity for solid-state batteries, there are still many aspects to be improved such as power density and rate performance. Therefore, in response to the challenges, we propose possible directions for future development, including the ways to prepare different kinds of solid electrolyte films to reduce the proportion of inactive substances in the cell. The advantages and disadvantages are discussed about three typical solid-state electrolyte films (inorganic solid electrolyte, solid polymer electrolyte, and composite solid electrolyte). In addition, potential candidate anodes with high capacity and cathodes with high voltage and/or high capacity are also discussed in details. The combination of lithium metal anodes with ultrahigh capacity and cathodes with both high capacity and high voltage is the current mainstream direction. However, the interface problems have become the most pressing factor on the application. Therefore, we introduce the origin of interfaces and interphases and discuss how to build a stable electrode/solid electrolyte interface. One thing is clear that artificial solid electrolyte interphases and composite solid electrolytes are effective to obtain stable anode/solid electrolyte interfaces, which can prevent lithium from constantly reacting with solid electrolytes, ensure the uniform lithium deposition and prevent the formation of lithium dendrites. For the cathode/solid electrolyte interface, reasonable composite cathodes, multilayer design, and composite solid electrolytes can optimize the electrode and interface for stable cycles at high voltages and high current densities. Furthermore, the contribution of high-throughput computations and machine learning is introduced in accelerating materials screening and development. Among them, progress has been made in solid electrolytes and artificial solid electrolyte interphases through materials genome engineering and machine learning. Finally, we provide some outlook for the future development. We hope that this Account could help understand the current status and inspire more future breakthrough for all-solid-state lithium batteries. © 2023 Accounts of Materials Research. Co-published by ShanghaiTech University and American Chemical Society. All rights reserved.

### 总序号 184 / 274｜RE184
- ZoteroKey: 7SEHYIWY
- 相关性等级: B
- 发表年份: 2020
- 作者: Sang, J.; Yu, Y.; Wang, Z.; Shao, G.
- 标题: Theoretical formulation of Li3: a + bNaXb(X = halogen) as a potential artificial solid electrolyte interphase (ASEI) to protect the Li anode
- 期刊: Physical Chemistry Chemical Physics
- DOI: 10.1039/d0cp00151a
- 摘要: A major problem against the realization of high energy density and safe solid Li-ion batteries lies in detrimental reactions at the interface between the lithium anode and the solid electrolytes. This makes it necessary to develop an artificial solid electrolyte interphase (ASEI) as an effective protective coating to the lithium anode, which is the "Holy Grail"to enable high energy density batteries owing to its extremely high capacity. Here in this work, we carried out high-throughput first-principles modelling in the framework of materials genome engineering to identify potential ASEIs based on lithium nitric halides Li3a+bNaXb (X: halogen F, Cl, Br, I). On the basis of comprehensive assessments covering material stability, ionic conductivity, elastic modulus, and electrochemical compatibility with Li and potential SSEs, we have identified lithium nitric halides such as Li6NCl3 as superb ASEI candidates in line with their adequate ionic conductivity and fairly wide electrochemical window from 0 to 2 V (vs. Li/Li+). This makes them compatible with the lithium anode and various well-recognized thiophosphate SSEs such as LGPS, Li6PS5Cl, and Li3PS4, which have typical reduction potentials around 1.71 V. Besides, the large elastic modulus (e.g. 61.12 GPa for Li6NCl3) could be highly effective against the formation of lithium dendrites. © the Owner Societies.

### 总序号 185 / 274｜RE185
- ZoteroKey: 4YGP3R69
- 相关性等级: C
- 发表年份: 2023
- 作者: Sato, K.; Yabuta, Y.; Kumada, K.; Fukui, K.-I.; Numao, M.; Kawada, T.
- 标题: Visualizing internal micro-damage distribution in solid oxide fuel cells
- 期刊: Journal of Power Sources
- DOI: 10.1016/j.jpowsour.2023.233059
- 摘要: Non-destructive evaluation of the bonding state between the components of all-solid-state power devices is important to ensure their performance and reliability. However, the thickness of all-solid-state power device components ranges from 10 to 100 μm, and their area ranges from 10 to 100 cm2. Furthermore, there are only a few methods for quantitatively observing large-area multi-layered interfaces, such as those in all-solid-state power devices, with a high spatial resolution. In this study, we investigated the use of terahertz waves, which are extremely permeable to oxides, in solid oxide fuel cells (SOFC), which are all-solid-state power devices, to evaluate the delamination of the interface between components. Specifically, the integrity of the cathode/intermediate layer interface of an anode-supported SOFC consisting of an anode/electrolyte/intermediate layer/cathode was evaluated. The obtained signals were classified using a self-organizing map, an information technology method, and then compared with the direct observation of the specimen cross-section. The classified terahertz wave signals and observation results were found to be in good agreement. Notably, this is the first time that terahertz waves have been used to quantitatively evaluate the interface delamination of all-solid-state power devices. © 2023

### 总序号 186 / 274｜RE186
- ZoteroKey: BC5EX7YL
- 相关性等级: A
- 发表年份: 2022
- 作者: Satpati, A.; Kandregula, G.R.; Ramanujam, K.
- 标题: Machine learning enabled high-throughput screening of inorganic solid electrolytes for regulating dendritic growth in lithium metal anodes
- 期刊: New Journal of Chemistry
- DOI: 10.1039/d2nj01827f
- 摘要: The Li-S secondary battery system has gained popularity owing to its advantage of a higher specific energy compared to Li-ion batteries. However, it suffers majorly due to Li dendrite formation, and the composition of the electrolyte plays an essential role in the formation of dendrites. The mechanical properties of the solid electrolyte and associated interphases can affect the microstructural evolution of the battery electrode and, consequently, its performance. The application of improved electrolytes having a reduced tendency of dendrite growth could enhance the application of Li-S battery systems as next-generation energy storage devices. Herein we applied machine learning (ML) tools for the generation of parameters and predict the structure-property correlation of electrolyte molecules. We have employed the decision tree regressor, random forest regressor, bagging regressor, and gradient boosting regression. It is, however, observed that gradient boosting regression performed the best in deciding the molecular properties in relation to the electrolyte performance. A total of 9353 materials with known properties were used to train the model before it was applied to 49 154 unknown molecules to predict their desirable properties using 134 descriptors. Finally, the best performing model was applied to the unknown molecules, and 30 compounds were shortlisted with suitable shear and bulk moduli, which are expected to have a lower dendrite forming tendency. The predicted materials are mostly metal borates of d block and f block elements. Considering the cost issue of lanthanides, some of the transition metal borates are finally assumed to be more suitable candidates as electrolytes in Li-S battery systems. The model is essentially successful in generating the structure-property correlation from a number of descriptors and a large pool of data. © 2022 The Royal Society of Chemistry.

### 总序号 187 / 274｜RE187
- ZoteroKey: W8YD3MMZ
- 相关性等级: A
- 发表年份: 2020
- 作者: Sendek, A.D.; Antoniuk, E.R.; Çubuk, E.D.; Ransom, B.; Francisco, B.E.; Buettner-Garrett, J.; Cui, Y.; Reed, E.J.
- 标题: Combining superionic conduction and favorable decomposition products in the crystalline lithium-boron-sulfur system: a new mechanism for stabilizing solid Li-ion electrolytes
- 期刊: ACS Applied Materials & Interfaces
- DOI: 10.1021/acsami.9b19091
- 摘要: We report a solid-state Li-ion electrolyte predicted to exhibit simultaneously fast ionic conductivity, wide electrochemical stability, low cost, and low mass density. We report exceptional density functional theory (DFT)-based room-temperature single-crystal ionic conductivity values for two phases within the crystalline lithium-boron-sulfur (Li-B-S) system: 62 (+9, -2) mS cm-1 in Li5B7S13 and 80 (-56, -41) mS cm-1 in Li9B19S33. We report significant ionic conductivity values for two additional phases: between 0.0056 and 0.16 mS/cm -1 in Li2B2S5 and between 0.0031 and 9.7 mS cm-1 in Li3BS3 depending on the room-temperature extrapolation scheme used. To our knowledge, our prediction gives Li9B19S33 and Li5B7S13 the second and third highest reported DFT-computed single-crystal ionic conductivities of any crystalline material. We compute the thermodynamic electrochemical stability window widths of these materials to be 0.50 V for Li5B7S13, 0.16 V for Li2B2S5, 0.45 V for Li3BS3, and 0.60 V for Li9B19S33. Individually, these materials exhibit similar or better ionic conductivity and electrochemical stability than the best-known sulfide-based solid-state Li-ion electrolyte materials, including Li10GeP2S12 (LGPS). However, we predict that electrolyte materials synthesized from a range of compositions in the Li-B-S system may exhibit even wider thermodynamic electrochemical stability windows of 0.63 V and possibly as high as 3 V or greater. The Li-B-S system also has a low elemental cost of approximately 0.05 USD/m2 per 10 μm thickness, which is significantly lower than that of germanium-containing LGPS, and a comparable mass density below 2 g/cm3. These fast-conducting phases were initially brought to our attention by a machine learning-based approach to screen over 12,000 solid electrolyte candidates, and the evidence provided here represents an inspiring success for this model. © © 2020 American Chemical Society.

### 总序号 188 / 274｜RE188
- ZoteroKey: 7AVFUNNY
- 相关性等级: A
- 发表年份: 2025
- 作者: Sha, W.; Han, Q.; Cheng, D.; Li, K.; Tian, L.; Tang, S.; Cao, Y.-C.
- 标题: Deep-learning-driven discovery of plasticizers for dry-processed solid-state electrolytes: high-throughput screening and experimental verification
- 期刊: Journal of Energy Storage
- DOI: 10.1016/j.est.2025.116293
- 摘要: Solid-state lithium batteries are poised for near-term commercialization, yet the development of advanced electrolytes remains crucial to enhancing energy density and expanding their operational temperature range. To identify promising plasticizers for composite polymer electrolytes and mitigate interfacial challenges, we employed high-throughput virtual screening (HTVS) driven by molecular representation learning. A novel cross-attention-based graph neural network model, CATNet, was developed for molecular property prediction. CATNet underwent pre-training on a dataset of 3.4 million molecules, followed by fine-tuning using a smaller dataset of a few hundred labeled molecular properties. Using a graph-based generative algorithm, fragment dissociation and random recombination of hundreds of traditional battery additives produced a candidate pool of over 1200 molecules. CATNet successfully identified 4-fluorobenzonitrile (FBN) as a promising plasticizer, with subsequent electrochemical characterization confirming its excellent ionic conductivity and electrochemical stability. Solid-state lithium batteries (LiFePO4/Li) employing FBN plasticizers and dry-processed electrolytes demonstrated an initial specific discharge capacity of 142 mAh/g and achieved a capacity retention of 87 % after 100 cycles. This study highlights the efficacy of combining pre-training and fine-tuning strategies to overcome the scarcity of labeled data in material science, paving the way for data-driven material optimization in solid-state lithium batteries and beyond. © 2025 Elsevier Ltd

### 总序号 189 / 274｜RE189
- ZoteroKey: PSXRZTD8
- 相关性等级: D
- 发表年份: 2024
- 作者: Shang, Y.; Kundi, V.; Pal, I.; Kim, H.N.; Zhong, H.; Kumar, P.; Kundu, D.
- 标题: Highly potent and low-volume concentration additives for durable aqueous zinc batteries: machine learning-enabled performance rationalization
- 期刊: Advanced Materials
- DOI: 10.1002/adma.202309212
- 摘要: The essential virtues of aqueous zinc battery chemistry stem from the energy-dense zinc metal anode and mild aqueous electrolytes. Yet, their incompatibility – as exposed by zinc's corrosion and associated dendrite problem – poses a challenge to achieving improved cycle life under practically relevant parameters. While electrolyte additives are a scalable strategy, additives that can function at low volume concentrations remain elusive. Here, through screening alkanol and alkanediol chemistries, 1,2-butanediol and pentanediol are unveiled as highly potent additives, which operate at a practical 1 volume% concentration owing to their ability to furnish dynamic solid–electrolyte interphase through pronounced interfacial filming. This unique mechanistic action renders effective corrosion and dendrite mitigation, resulting in up to five to twenty-fold zinc cyclability enhancement with a high Coulombic efficiency (up to 99.9%) and improved full-cell performance under demanding conditions, including at elevated temperatures. A machine learning-based analysis is presented to rationalize the additive performance relative to critical physicochemical descriptors, which can pave the way for a rational approach to efficient additive discoveries. © 2023 The Authors. Advanced Materials published by Wiley-VCH GmbH.

### 总序号 190 / 274｜RE190
- ZoteroKey: GP4UALIU
- 相关性等级: D
- 发表年份: 2025
- 作者: Sharma, A.; Chilipi, R.; V Praveen Kumar, K.V.P.
- 标题: Development of model predictive control for three-stage MMC-based solid state transformer to interconnect high and low voltage AC grids
- 期刊: IEEE Transactions on Industry Applications
- DOI: 10.1109/TIA.2025.3618598
- 摘要: The growing need for flexible and efficient power conversion has driven interest in solid-state transformers (SSTs) as a potential alternative to conventional transformers. This paper investigates a three-stage modular multilevel converter (MMC)-based SST designed for interfacing AC grids operating at different voltage levels while seamlessly integrating solar photovoltaic (SPV), battery energy storage (BES), and electric vehicle (EV) charging units. This paper further contributes a finite control-set model predictive control (FCS-MPC) scheme for the three-stage SST. Mathematical modeling of the SST is carried out, and prediction models for current and voltage are developed for each stage. Multi-variable cost functions are employed to directly generate switching pulses for the converters of the SST by incorporating system constraints directly into the optimization process. This approach eliminates the need for meticulous tuning, pulse width modulators, and reduces switching frequency. Furthermore, this paper also examines the AC fault ride-through operation of the SST during AC faults at high-voltage and low-voltage grids. In addition, a power management strategy is also investigated in this study to ensure optimal power distribution, efficient SPV and BES utilization, and dynamic local load management. A series of experiments is conducted on the hardware-in-loop platform to validate the advanced functionalities of the proposed FCS-MPC. The effectiveness of the proposed FCS-MPC against conventional control technique under both steady-state and dynamic conditions is presented. © 1972-2012 IEEE.

### 总序号 191 / 274｜RE191
- ZoteroKey: 82ZHFXFW
- 相关性等级: A
- 发表年份: 2025
- 作者: Shen, J.; Chen, J.; Xu, X.; Li, J.; Wang, Z.; Wang, Y.; Lin, P.; Sun, J.; Huang, B.; Zhao, T.
- 标题: Engineering d-p orbital hybridization in a single-atom-based solid-state electrolyte for lithium-metal batteries
- 期刊: Angewandte Chemie International Edition
- DOI: 10.1002/anie.202419367
- 摘要: Regulating lithium salt dissociation kinetics by enhancing the interaction between inorganic fillers and lithium salts is vital for enhancing the ionic conductivity in solid-state composite polymer electrolytes (CPEs). However, the influence of fillers’ external electronic environments on lithium salt dissociation dynamics remains unclear. Here, we design single-atom sites in metal–organic framework fillers for poly(ethylene oxide) (PEO)-based CPEs, boosting lithium salt dissociation through an electrocatalytic strategy. This strategy enhances lithium-ion conductivity by tuning the coupling strength between the d and p orbitals of the fillers, as captured by a newly identified descriptor (λ) via high-throughput density functional theory (DFT) calculations and machine learning. The optimal single atom (Ti) sites are incorporated into a ZIF-8 matrix for PEO-based CPEs, achieving an ionic conductivity exceeding 10−3 S cm−1 at 30 °C. Additionally, the electrolyte forms a robust solid electrolyte interphase and is compatible with LiCoO<inf>2</inf>, LiNi<inf>0.9</inf>Co<inf>0.05</inf>Mn0.05O<inf>2</inf>, and sulfur cathodes. Consequently, the solid-state lithium metal battery with the electrolyte demonstrates excellent cycling stability, maintaining performance over 5000 cycles at 10 C with LiFePO4 cathodes and stable operation at −30 °C. These findings highlight the transformative potential of engineering d-p orbital hybridization by incorporating single-atom sites into inorganic fillers for designing highly ion-conductive CPEs. © 2024 Wiley-VCH GmbH.

### 总序号 192 / 274｜RE192
- ZoteroKey: ISP6CTS4
- 相关性等级: C
- 发表年份: 2023
- 作者: Shi, P.; Ma, J.; Liu, M.; Guo, S.; Huang, Y.; Wang, S.; Zhang, L.; Chen, L.; Yang, K.; Liu, X.; Li, Y.; An, X.; Zhang, D.; Cheng, X.; Li, Q.; Lv, W.; Zhong, G.; He, Y.-B.; Kang, F.
- 标题: A dielectric electrolyte composite with high lithium-ion conductivity for high-voltage solid-state lithium metal batteries
- 期刊: Nature Nanotechnology
- DOI: 10.1038/s41565-023-01341-2
- 摘要: The ionic conductivity of composite solid-state electrolytes does not meet the application requirements of solid-state lithium (Li) metal batteries owing to the harsh space charge layer of different phases and low concentration of movable Li+. Herein, we propose a robust strategy for creating high-throughput Li+ transport pathways by coupling the ceramic dielectric and electrolyte to overcome the low ionic conductivity challenge of composite solid-state electrolytes. A highly conductive and dielectric composite solid-state electrolyte is constructed by compositing the poly(vinylidene difluoride) matrix and the BaTiO<inf>3</inf>–Li<inf>0.33</inf>La<inf>0.56</inf>TiO<inf>3–x</inf> nanowires with a side-by-side heterojunction structure (PVBL). The polarized dielectric BaTiO<inf>3</inf> greatly promotes the dissociation of Li salt to produce more movable Li+, which locally and spontaneously transfers across the interface to coupled Li<inf>0.33</inf>La<inf>0.56</inf>TiO<inf>3–x</inf> for highly efficient transport. The BaTiO<inf>3</inf>–Li<inf>0.33</inf>La<inf>0.56</inf>TiO<inf>3–x</inf> effectively restrains the formation of the space charge layer with poly(vinylidene difluoride). These coupling effects contribute to a quite high ionic conductivity (8.2 × 10−4 S cm−1) and lithium transference number (0.57) of the PVBL at 25 °C. The PVBL also homogenizes the interfacial electric field with electrodes. The LiNi<inf>0.8</inf>Co<inf>0.1</inf>Mn<inf>0.1</inf>O<inf>2</inf>/PVBL/Li solid-state batteries stably cycle 1,500 times at a current density of 180 mA g−1, and pouch batteries also exhibit an excellent electrochemical and safety performance. © 2023, The Author(s), under exclusive licence to Springer Nature Limited.

### 总序号 193 / 274｜RE193
- ZoteroKey: TR9GCPS2
- 相关性等级: A
- 发表年份: 2025
- 作者: Shin, W.; Kim, J.; Sun, J.; Hwang, J.; Kim, J.; Min, K.
- 标题: Surface orientation-dependent adhesion behavior in Na-cathode and solid-state electrolyte interfaces using machine learning interatomic potential
- 期刊: Journal of Power Sources
- DOI: 10.1016/j.jpowsour.2025.237670
- 摘要: The interfacial adhesion between the cathode and solid-state electrolyte (SSE) presents a critical hurdle in the advancement of all-solid-state sodium-ion batteries, directly impacting structural integrity and long-term cycling performance. This study investigates the adhesion characteristics of the cathode/SSE interface via Steered Molecular Dynamics (SMD) simulations, leveraging the accuracy of Machine Learning Interatomic Potentials (MLIP). Specifically, we selected Na<inf>3</inf>Zr<inf>2</inf>Si<inf>2</inf>PO<inf>12</inf> (NZSP) and O3-NaNi<inf>0</inf>.<inf>5</inf>Mn<inf>0</inf>.<inf>5</inf>O<inf>2</inf> as representative SSE and cathode materials, respectively, owing to their demonstrated chemical and electrochemical stability. Four distinct interfacial configurations were systematically constructed by pairing two crystallographically different surfaces from each material. MLIP-SMD simulations were employed to quantify interfacial adhesion by computing the maximum force, work of adhesion, and separation distance. The results reveal that the Cathode(100)/SSE(100) interface exhibits superior adhesion, characterized by a significantly increased separation distance and work of adhesion, compared to other configurations. These findings underscore the paramount influence of surface crystallographic orientation on the mechanical stability of the cathode-electrolyte interface, offering crucial insights for the rational design of mechanically robust interfaces in solid-state sodium-ion batteries. © 2025 Elsevier B.V.

### 总序号 194 / 274｜RE194
- ZoteroKey: IANXVDSJ
- 相关性等级: C
- 发表年份: 2025
- 作者: Shojaei, M.J.; Sivarajah, A.; Safdar, T.; Magdysyuke, O.V.; Leung, C.L.A.; Huang, C.
- 标题: Advanced battery cathode microstructure analysis through operando synchrotron X-ray tomography and super-resolution deep learning
- 期刊: Solid State Ionics
- DOI: 10.1016/j.ssi.2025.116818
- 摘要: Lithium ion batteries are pivotal for clean energy storage and mitigating climate change. In this study, we employ operando synchrotron X-ray computed tomography to investigate the dynamic evolution of battery cathode microstructure. We focus on tracking changes in porosity and pore size distribution at the microscale and cathode thickness at the macroscale during the lithiation and delithiation processes within a commercially configured battery. Image quality was enhanced using both conventional image processing methods and a Super-Resolution Convolutional Neural Network (SRCNN) model. Our findings revealed a slight increase in the cathode solid volume fraction and specific surface area as the battery transitioned from its pristine state to fully lithiated, followed by a reduction during delithiation. This behavior was attributed to the expansion of the cathode material and phase transitions during lithiation, which split larger pores into smaller ones, as evidenced by the increase in surface area. Cathode thickness also exhibited expansion during lithiation and contraction during delithiation. These results offer valuable insights into the structural changes that contribute to battery aging, helping researchers better understand how these different parameters change over time. This understanding is crucial for designing more durable and sustainable batteries in the future, both in terms of specific design and material selection, to enhance resistance during charge and discharge cycles to improve performance and longevity. © 2025 The Authors

### 总序号 195 / 274｜RE195
- ZoteroKey: 3QFR8WTK
- 相关性等级: D
- 发表年份: 2025
- 作者: Singh Rajput, A.S.; Das, M.; Kapil, S.
- 标题: Machine-learning-based optimization of hybrid electrochemical magnetorheological finishing process to achieve nano finishing on additively manufactured biomaterial
- 期刊: Advances in Materials and Processing Technologies
- DOI: 10.1080/2374068X.2025.2474327
- 摘要: Powder Bed Fusion-Laser Beam (PBF-LB) is a form of additive manufacturing that entails the incremental layering of materials to construct complex multi-layered structures. The precise comprehension of the temporal and spatial variations of the entire structure. Individual tracks, layers, and the molten pool are indispensable for regulating aberrant deposition patterns and fabricating targeted PBF-LB components. However, the PBF-LB fabricated parts’ poor surface quality is a significant challenge. The Hybrid Electrochemical Magnetorheological (H-ECMR) polishing technique integrates mechanical abrasion with electrochemical reactions to enhance the surface characteristics of parts created through additive manufacturing. Herein, the Magnetorheological (MR) is used as the polishing media, and its carrier medium is replaced with an electrolyte to enable an electrochemical reaction. In the present work, machine learning-based optimisation, i.e. Artificial Neural Network, is implemented to optimise the process parameters to attain maximum surface reduction. The average surface roughness (R<inf>a</inf>) value of 12.56 µm is lowered to 34.56 µm on the Ti-6Al-4 V polished surface at optimised process parameters. Furthermore, the electrochemical reaction between the workpiece and the electrolyte forms a dense and consistent oxide layer on the polished surface, increasing the corrosion resistance of the PBF-LB fabricated part. © 2025 Informa UK Limited, trading as Taylor & Francis Group.

### 总序号 196 / 274｜RE196
- ZoteroKey: BAWGBMAM
- 相关性等级: D
- 发表年份: 2006
- 作者: Singh, B.P.; Murthy, T.S.R.; Jayaraman, G.; Adikesavulu, A.K.; Malik, J.M.; Bhageria, S.C.; Khan, M.I.
- 标题: Effect of mercaptan sulphur on insulation performance of hvdc converter transformers
- 期刊: 
- DOI: 
- 摘要: It has been recently reported that a number of HVDC transformer failures are attributed to the presence of higher content of mercaptan sulphur in oil. The mercaptan sulphur reacts with the copper conductor and forms copper sulphide on the surface. These become the sites for initiation of partial discharges causing damage to the layers of paper in contact with the conductor. The copper sulphide thus formed also migrates to other layers of paper causing reduction in insulation resistivity. In order to study the above phenomena, several samples of paper insulated copper conductors impregnated with fresh transformer oil have been subjected to ageing at 105°C and 140°C up to 2000 hrs. The conductors are kept fully dipped in transformer oil with different mercaptan concentrations. The experiments were conducted with concentration of mercaptan up to 100 ppm. Different concentrations of mercaptan are achieved by adding either Mercaptobenzothiozole or standard mercaptan such as Octadecyl Mercaptan. The electrical properties of paper measured at regular interval of ageing include variation in tan δ, capacitance, surface resistance, volume resistivity, partial discharge inception, extinction and magnitude as well as A.C. breakdown voltage. The instruments used for chemical and metallurgical properties are Scanning Electron Microscope (SEM), Energy Dispersive Analysis of X-ray (EDAX), Electron Scanning Chemical Analyser (ESCA), Atomic Absorption Spectro Photometer (AAS) and Ion Chromotograph (IC) The degree of polymerization (DP) of paper was estimated as per IEC-60450. The electrical tests show a marginal variation in tan δ and resistivity. The metallurgical and chemical studies show the presence of copper and sulphur on the paper surface immediately in contact with copper conductor. The DP values of several paper samples analysed yield results between 430 and 840 suggesting a considerable degradation in mechanical strength of paper. The ESCA analysis of typical deposit on paper indicates the transfer of copper and sulphur from conductor to paper. It shows the energy peaks at 932 and 162 ev and mass concentrations of 5.67% and 2.07% corresponding to copper (2p) and sulphur (2p) respectively. Experiments were conducted with paper insulated copper conductor dipped in transformer oil with air and continuous N<inf>2</inf> bubbling through oil. Additional experiment was also carried out with N<inf>2</inf> blanketing in bath at 140°C with an inner pressure of 90 psi in stainless steel pressure vessel. The tests indicate partial deterioration of some of the properties.

### 总序号 197 / 274｜RE197
- ZoteroKey: I9FHTYNH
- 相关性等级: D
- 发表年份: 1989
- 作者: Stettiner, Y.
- 标题: An adaptive non-parametric estimation algorithm of an N dimensional PDF for a bates classifier application
- 期刊: 
- DOI: 10.1109/EEIS.1989.720152
- 摘要: A Bayesian classifier requires the knowledge of the conditional Probability Density Function (PDF) of the feature vector for all the possible classes. These PDFs are estimated from a manually classified database, an effort that becomes increasingly difficult as the dimension of the feature vector is going up and larger databases are required. In this paper, a non parametric algorithm capable of accurate estimation of continuous multi dimensional PDFs of arbitrary shape from a relatively small database is presented. It employs an N dimensional histogram with adaptive cell sizes that best fit the PDF's shape and the database size. In a second phase, the cells' boundaries are dithered and new histograms are accumulated and averaged. The result is an N dimensional surface that is accurate and smooth rather than having the staircase appearance typical of conventional histograms. The method was used in the design of a Voice-Operated-Switch (VOX) for SSB speech channels. © 1990 IEEE.

### 总序号 198 / 274｜RE198
- ZoteroKey: 8FSD6PTC
- 相关性等级: D
- 发表年份: 2024
- 作者: Stock, S.; Böhm, J.; Ank, M.; Rath, P.; Lienkamp, M.; Daub, R.
- 标题: Data-driven approaches for the fast formation of lithium-ion pouch cells using operando gassing analysis
- 期刊: Journal of Power Sources
- DOI: 10.1016/j.jpowsour.2024.234858
- 摘要: Formation is among the most time-intensive process steps during lithium-ion battery production due to complex electrochemical reactions. To reduce production costs, fast formation strategies are required that do not diminish the solid electrolyte interphase (SEI) and thus the cell quality. In this work, a novel approach to optimize formation based on inline gas analysis is presented. Critical potential ranges for SEI formation are revealed by coupling impedance analysis with gas volume measurement using a pouch cell with a gold wire reference electrode and a cell expansion bracket. Based on the gas evolution profile of 4 Ah NMC/graphite pouch cells, two formation strategies were derived that reduce the processing time from approx. 53.3 h to 5.3 h and 2.4 h. A comprehensive end-of-line (EOL) test, which included a 72 h calendar aging, C/3 capacity determination as well as EIS and DCIR measurements at 80%, 50%, and 20% SOC, showed no significant decrease in cell quality. The subsequent cycle life test revealed an 11.5% reduced mean cycle life for the 5.3 h formation protocol, and a 6.6% increased cycle life for the 2.4 h formation protocol, in relation to a common three-cycle reference protocol. Finally, early cycle life prediction was performed to enable a rapid evaluation of the cell quality using the first 50 cycles from cycle life testing only. A mean test accuracy of 7.4% was achieved when using multiple input features from the EOL test and early cycling. The results highlight the great potential of data-driven approaches to optimize formation strategies and accelerate process development in battery production. © 2024 The Authors

### 总序号 199 / 274｜RE199
- ZoteroKey: N5SSQVZK
- 相关性等级: A
- 发表年份: 2025
- 作者: Sun, J.; Song, J.; Kim, J.; Jeong, J.; Kim, E.; Kim, J.; Park, T.; Min, K.
- 标题: Cation-disordered high-entropy garnet structures as solid-state electrolytes for all-solid-state batteries: machine learning-driven discovery
- 期刊: ACS Applied Materials & Interfaces
- DOI: 10.1021/acsami.5c09935
- 摘要: Exploring the vast chemical space of high-entropy (HE) solid-state electrolytes (SSEs) has become a highly active area of battery studies owing to the exceptional performance of all-solid-state batteries (ASSBs) with higher energy density and improved safety. The compositional complexity and extensive chemical space inherent to HE SSEs pose significant challenges for their investigation via conventional methodologies such as experimental approaches and density functional theory (DFT) calculations. In this study, we propose a novel material screening methodology aimed at accelerating the exploration of promising HE SSEs while maintaining reasonable computational costs and efficiency. Specifically, we introduce a machine learning (ML)-based screening framework to evaluate 4348 cation-disordered high-entropy (CDHE) garnet-type SSE candidates derived from the well-known Li<inf>7</inf>La<inf>3</inf>Zr<inf>2</inf>O<inf>12</inf>structure. First, the ML-based surrogate model was incorporated to screen electron-conducting (bandgap (E<inf>g</inf>) < 1 eV) and thermodynamically unfavorable (energy above the convex hull (E<inf>hull</inf>) > 0.040 eV/atom). Second, the crystal Hamiltonian graph neural network (CHGNet), a recently developed machine learning interatomic potential, was adapted to find the most stable atomic configuration of each composition with the following further DFT relaxations. Third, the CHGNet potential was fine-tuned on the CDHE garnet-type materials. Then, the elastic properties were calculated with retrained CHGNet to confirm whether the candidate materials could suppress dendrite formation and exhibit interfacial stability. Finally, molecular dynamics (MD) simulations equipped with fine-tuned CHGNet potential were conducted to investigate the lithium diffusion characteristics of CDHE garnet-type materials, resulting in the confirmation of three promising CDHE garnet-type candidates with ionic conductivities exceeding 10–4S/cm at room temperature. © 2025 American Chemical Society

### 总序号 200 / 274｜RE200
- ZoteroKey: HHW42UUI
- 相关性等级: B
- 发表年份: 2022
- 作者: Sun, Q.; Xiang, Y.; Liu, Y.; Xu, L.; Leng, T.; Ye, Y.; Fortunelli, A.; Goddard III, W.A.; Cheng, T.
- 标题: Machine learning predicts the X-ray photoelectron spectroscopy of the solid electrolyte interface of lithium metal battery
- 期刊: Journal of Physical Chemistry Letters
- DOI: 10.1021/acs.jpclett.2c02222
- 摘要: X-ray photoelectron spectroscopy (XPS) is a powerful surface analysis technique widely applied in characterizing the solid electrolyte interphase (SEI) of lithium metal batteries. However, experiment XPS measurements alone fail to provide atomic structures from a deeply buried SEI, leaving vital details missing. By combining hybrid ab initio and reactive molecular dynamics (HAIR) and machine learning (ML) models, we present an artificial intelligence ab initio (AI-ai) framework to predict the XPS of a SEI. A localized high-concentration electrolyte with a Li metal anode is simulated with a HAIR scheme for ∼3 ns. Taking the local many-body tensor representation as a descriptor, four ML models are utilized to predict the core level shifts. Overall, extreme gradient boosting exhibits the highest accuracy and lowest variance (with errors ≤ 0.05 eV). Such an AI-ai model enables the XPS predictions of ten thousand frames with marginal cost. © 2022 American Chemical Society.

### 总序号 201 / 274｜RE201
- ZoteroKey: 6CLVBCY8
- 相关性等级: D
- 发表年份: 2008
- 作者: Sundara Rajan, J.S.; Dwarakanath, K.; Naidu, C.J.; Tripathy, A.K.
- 标题: Monitoring of total and mercapt an sulphur under combined thermal electrical ageing of paper-oil insulation system
- 期刊: 
- DOI: 10.1109/ICDL.2008.4622506
- 摘要: Corrosion of copper conductors due to Sulphur in transformer oil is a serious problem affecting both Power and converter transformers. The reactive and corrosive sulphur components are of very low order in fresh transformer oils but during service, some sulphur components are converted to reactive and corrosive forms which react with copper forming copper sulphide. Copper sulphide migrates from conductor surface to outer layers of paper and from there it is carried to other parts of the transformer. Since copper sulphide is conductive, it affects the voltage distribution leading to surface discharges. The paper insulation is damaged due to these discharges and leads to breakdown of insulation. In this study, samples of paper insulated conductors are subjected to combined thermal/electrical ageing and Total sulphur and Mercaptan sulphur levels of oil are regularly monitored. Mercaptan is also added to oil and then subjected to thermal ageing and measurements are repeated to determine the rate of Mercaptan sulphur consumption in oil. The discharge characteristics of the insulation were also studied after thermal/electrical ageing for establishing correlation between copper corrosion and PD characteristics.

### 总序号 202 / 274｜RE202
- ZoteroKey: URIQF4C5
- 相关性等级: A
- 发表年份: 2025
- 作者: Tai, Y.-T.; Tian, H.-K.
- 标题: Revealing cobalt-induced Li-ion trapping at the LATP/LCO interface with a fine-tuned machine learning interatomic potential
- 期刊: Chemical Communications
- DOI: 10.1039/d5cc03941j
- 摘要: We investigate how Co migration from LiCoO<inf>2</inf> into the solid electrolyte LATP impacts Li-ion transport using fine-tuned machine learning interatomic potentials. Our simulations reveal that Co substitution at Ti sites induces local Li-ion trapping and disrupts long-range diffusion pathways. This study provides atomistic insights into interfacial resistance in all-solid-state batteries and highlights a predictive framework for interface design. © 2025 The Royal Society of Chemistry.

### 总序号 203 / 274｜RE203
- ZoteroKey: YZGB2XTI
- 相关性等级: A
- 发表年份: 2025
- 作者: Tao, K.; He, W.; Chen, A.; Han, Y.; Li, J.
- 标题: Harnessing lateral transfer learning for pioneering solid electrolyte interphase innovation
- 期刊: Energy Storage Materials
- DOI: 10.1016/j.ensm.2025.104034
- 摘要: The rapid growth in energy storage demands, particularly in electric vehicles and portable electronics, has positioned solid-state batteries (SSBs) at the forefront of cutting-edge research. Compared to conventional lithium-ion batteries, SSBs offer significant advantages, including enhanced safety, higher energy density, and extended cycle life. However, a major challenge lies in identifying solid electrolyte interphase (SEI) materials with high shear modulus (G<inf>s</inf>) and exceptional ion transport properties to prevent lithium dendrite formation and improve overall battery performance. Here, we introduce an innovative approach utilizing lateral transfer learning to accelerate the discovery of high-performance SEI materials. Traditional machine learning models often require large datasets, which are typically unavailable for specialized material properties like G<inf>s</inf>. To address this, we applied lateral transfer learning, transferring knowledge from models trained on larger datasets (bandgap data) to predict G<inf>s</inf> within smaller datasets. By leveraging Crystal Graph Convolutional Neural Networks (CGCNN), the method effectively captures structural relationships at the atomic level, achieving a G<inf>s</inf> prediction accuracy of 90 %, ultimately identifying 12 promising SEI candidates. This sophisticated methodology not only accelerates material discovery but also opens new pathways for deploying artificial intelligence in advanced energy materials, driving progress toward safer and more efficient SSBs. © 2025

### 总序号 204 / 274｜RE204
- ZoteroKey: WLFXEH5F
- 相关性等级: B
- 发表年份: 2023
- 作者: Tao, K.; Wang, Z.; Han, Y.; Li, J.
- 标题: Rapid discovery of inorganic-organic solid composite electrolytes by unsupervised learning
- 期刊: Chemical Engineering Journal
- DOI: 10.1016/j.cej.2022.140151
- 摘要: Inorganic-organic solid composite electrolytes (SCEs) have been widely concerned owing to their excellent film forming performance, good wettability and low flammability. However, their high polymer crystallinity leads to the low ionic conductivity (σ), seriously impeding practical applications. Discovering SCEs with high σ through trial-and-error experiments and high-throughput calculations from massive material search space is an impractical task. The severe scarcity of experimental data on known SCEs even limits the utilization of supervised learning. Here, we adopted an unsupervised learning (UL) model to discover new SCEs with high σ based on <50 known experimental data. Our model revealed the key physical factors that affected the σ and clustered most of the known SCEs with high σ into four groups. From that we rapidly identified 49 promising SCEs with high σ, compared them with previous experimental results, and found two structures with the lowest Li+ migration activation energy (only 0.212 eV). This work fully exploited the potential of UL to overcome the limitations of data scarcity in material discovery. Importantly, we shortened the screening period of SCEs by ∼23 years, providing a new idea for the rapid discovery and targeted design of materials for solid-state batteries. © 2022 Elsevier B.V.

### 总序号 205 / 274｜RE205
- ZoteroKey: KRFVMDLP
- 相关性等级: A
- 发表年份: 2025
- 作者: Tawfik, S.A.; Berk, J.; Walsh, T.R.; Rana, S.; Venkatesh, S.
- 标题: Accelerated discovery of solid-state electrolytes using bayesian optimization
- 期刊: Journal of Physical Chemistry C
- DOI: 10.1021/acs.jpcc.5c00954
- 摘要: Current lithium batteries do not fully meet the longevity and safety requirements of electric vehicles. Novel solid-state lithium-ion batteries could be a compelling solution to these problems. In this work, we unravel some of these new materials with potentially high lithium conductivity by using a Bayesian optimization approach. This involves exploring the material space for new solid-state electrolyte materials with the objective of maximizing lithium diffusivity. The materials selected by the Bayesian optimization algorithm are then examined using ab initio molecular dynamics to estimate their diffusion energy barrier. We establish that the materials are electronic insulators, a requirement in electrolyte materials, by computing the electronic bandgaps of each of the selected materials using a hybrid exchange method and then examine the stability of the materials at the lithium metal anode interface by computing the crystal decomposition energies. Out of the selected materials, we find that Li<inf>3</inf>YBr<inf>6</inf> has a reasonably low diffusion barrier, a high bandgap, and is potentially the most stable material at the lithium metal interface. In addition to introducing stable and high-diffusivity solid-state electrolyte materials, our work presents a material discovery method that can be applied to a broad range of applications. © 2025 American Chemical Society.

### 总序号 206 / 274｜RE206
- ZoteroKey: FSYV8J8D
- 相关性等级: A
- 发表年份: 2025
- 作者: Tawfik, S.A.; La, L.; Nguyen, T.M.; Tran, T.; Gupta, S.; Venkatesh, S.
- 标题: Scale matters: simulation of nanoscopic dendrite initiation in lithium solid electrolyte interphases using a machine learning potential
- 期刊: Journal of Materials Chemistry A
- DOI: 10.1039/d4ta08189g
- 摘要: Although lithium solid state electrolytes show promise in mitigating the chemical instabilities of liquid electrolytes in today's mainstream rechargeable batteries, solid state electrolytes still suffer from dendrite formation, which leads to battery degradation and short circuiting. Dendrite initiation and propagation in specific solid state electrolyte materials has been explained, at a microscopic scale, as emerging from the lithium filling of pores within the solid state electrolytes via microcracks. At the atomistic scale, the thermodynamic instability of many solid state electrolyte materials can explain their susceptibility to crystal decomposition upon contact with the lithium anode. However, for a more complete picture of the dendrite formation mechanisms, an understanding of the dendrite initiation mechanism at the intermediate nanoscopic scale is required. This work applies a machine learning potential (DIEP) for simulating six different solid state electrolyte-lithium interfaces at 300 K and 1000 K, with model sizes ranging from 18k to 36k atoms, for durations exceeding 20 ps. Our simulations show that the lithium dendrite initiation process can have an underpinning nanoscopic mechanism, in which the crystal decomposition by direct lithium interaction leads to the clustering of lithium. The simulations also suggest a possible mechanism for the creation of voids within the solid-electrolyte interphase, which have been observed in the Li|Li<inf>6</inf>PS<inf>5</inf>Cl|Li interface. © 2025 The Royal Society of Chemistry.

### 总序号 207 / 274｜RE207
- ZoteroKey: ZQCUG9KJ
- 相关性等级: D
- 发表年份: 2022
- 作者: Terabe, K.; Tsuruoka, T.; Tsuchiya, T.; Hasegawa, T.
- 标题: Ionic nanoarchitectonics for artificial intelligence devices
- 期刊: 
- DOI: 
- 摘要: Ionic devices that operate by ion transport in solids have been studied extensively as energy devices such as all-solid-state batteries and fuel cells, but in recent years, they have also attracted attention as next-generation artificial intelligence devices. By controlling local ion transport near interfaces between electrodes and ionic conductors, interesting properties, which are not available with conventional semiconductor devices, are obtained. We call this method as ionic nanoarchitectonics. Among the nanoionic devices with various properties created by the ionic nanoarchitectonics, atomic switches and artificial intelligence devices such as artificial synapses and decision-making devices are introduced. © Springer Nature Switzerland AG 2022. All rights are reserved.

### 总序号 208 / 274｜RE208
- ZoteroKey: 6PQT2CS2
- 相关性等级: C
- 发表年份: 2025
- 作者: Tian, A.; He, L.; Ding, T.; Dong, K.; Wang, Y.; Jiang, J.
- 标题: A generic physics-informed neural network framework for lithium-ion batteries state of health estimation
- 期刊: Energy
- DOI: 10.1016/j.energy.2025.137215
- 摘要: Accurate, practical, and robust battery state of health (SOH) assessment is crucial for the efficient and reliable operation of electric vehicles. However, reliable and precise battery SOH estimation remains challenging due to the complexity of battery aging models and the difficulty in parameter identification. In this paper, a general physics-informed neural network (PINN) framework is proposed, which uses a two-branch structure to achieve accurate estimation of SOH. Specifically, the degradation model is established by reconstructing the solid electrolyte interphase (SEI) film growth model using Universal Differential Equations (UDE). The extracted features are input into the first multilayer perception (MLP) branch to generate a preliminary SOH estimation. These features, initial SOH and the partial derivative of SOH to features are innovatively input into the degradation model represented by the second MLP branch, and the SEI growth model is explicitly simulated. Finally, the SEI film volume prediction results are mapped back to SOH. An applied voltage window (approximately 71 %–90 % state of charge range) is designed to extract 13 effective health indicators, making the method applicable to different battery types and charge-discharge protocols. Additionally, 83 batteries and 34,696 data samples including five experimental LFP/graphite batteries and three others with datasets are used to validate proposed approach. The mean absolute percentage error (MAPE) is 0.97 % across all test sets. Compared with other network architectures, the proposed PINN framework demonstrates excellent performance in all normal, small samples and transfer tests. © 2025 Elsevier Ltd

### 总序号 209 / 274｜RE209
- ZoteroKey: 2I8CMS73
- 相关性等级: A
- 发表年份: 2025
- 作者: Türk, H.; Tisi, D.; Ceriotti, M.
- 标题: Reconstructions and dynamics of β-lithium thiophosphate surfaces
- 期刊: PRX Energy
- DOI: 10.1103/5hf9-hlj6
- 摘要: Lithium thiophosphate (LPS) is a promising solid electrolyte for next-generation lithium-ion batteries due to its superior energy storage, high ionic conductivity, and low-flammability properties. Despite its potential, the high reactivity of LPS with common contaminants such as atmospheric water, preparation solvents, and electrode materials poses significant challenges for commercialization. The lack of understanding regarding the structure, morphology, and chemical behavior of the surface of LPS slows down the search for solutions to these issues. Here, we utilize a machine-learning interatomic potential to achieve a fundamental atomistic understanding of the mechanical and chemical properties of the β-Li3PS4 surfaces. Employing molecular-dynamics simulations, we identify relevant complexions formed by surface reconstructions, determine their surface energies, and compute the Wulff shape of β-LPS. The most stable complexions exhibit properties distinctly different from the bulk, including amorphization, increased density, decreased conductivity, and large deformation of the structural building blocks. We demonstrate that these surfaces are not static but undergo significant dynamical activity at room temperature, which is clearly identified by an analysis featuring a time-averaged structural descriptor. Finally, we examine the changes of the electronic structure induced by the surface complexions as well as their effect on the reaction enthalpy with water, which provides us with details on changes in surface reactivity and active sites, underlining the importance of investigating surface complexions under realistic conditions. © 2025 authors. Published by the American Physical Society. Published by the American Physical Society under the terms of the "https://creativecommons.org/licenses/by/4.0/"Creative Commons Attribution 4.0 International license. Further distribution of this work must maintain attribution to the author(s) and the published article's title, journal citation, and DOI.

### 总序号 210 / 274｜RE210
- ZoteroKey: LACTN5P7
- 相关性等级: B
- 发表年份: 2021
- 作者: Ueno, K.; Ichikawa, K.; Sato, K.; Sugita, D.; Yotsuhashi, S.; Takeuchi, I.
- 标题: Robust and efficient calculation of activation energy by automated path search and density functional theory
- 期刊: Physical Review Materials
- DOI: 10.1103/PhysRevMaterials.5.033801
- 摘要: Because inorganic solid electrolytes are one of the key components for application to all-solid-state batteries, high-ionic-conductivity materials must be developed. Therefore we propose a method of efficiently evaluating the activation energy of ionic diffusion by calculating a potential-energy surface (PES), searching for the optimal diffusion path by an algorithm developed using dynamic programming (DP), and calculating the corresponding activation energy by the nudged elastic band (NEB) method. Taking β-Li3PS4 as an example, the activation energy of Li-ion diffusion was calculated as 0.43, 0.25, and 0.40 eV in the a-, b-, and c-axis directions, respectively, which is in good agreement with previously reported values. By comprehensively searching for the lowest energy path by PES-DP, the arbitrariness of the path selection can be eliminated, and the activation energy must only be calculated using the NEB method a few times, which greatly reduces the computational cost required for evaluating activation energy and enables the high-throughput screening of solid-state electrolytes. © 2021 American Physical Society.

### 总序号 211 / 274｜RE211
- ZoteroKey: FVMXLDK8
- 相关性等级: B
- 发表年份: 2024
- 作者: Urata, S.; Kayaba, N.
- 标题: Li diffusion in oxygen-chlorine mixed anion borosilicate glasses using a machine-learning simulation
- 期刊: Journal of Chemical Physics
- DOI: 10.1063/5.0222015
- 摘要: Lithium-ion conducting borate glasses are suitable for solid-state batteries as an interfacial material between a crystalline electrolyte and an electrode, thanks to their superior formability. Chlorine has been known to improve the electron conductivity of borate glasses as a secondary anion. To examine the impact of chlorine on lithium dynamics, molecular dynamics (MD) simulations were performed with a machine-learning interatomic potential (MLIP). The accuracy of the MLIP in modeling chlorine-doped lithium borate (LBCl) and borosilicate (LBSCl) glasses was verified by comparing with available experimental data on density, neutron diffraction S(q), and glass transition temperatures (T<inf>g</inf>). While the MLIP-MD simulations underestimated the density when an isobaric-isothermal (NPT) ensemble was used, the glass models relaxed using the NPT ensemble after a melt-quench simulation employing a canonical (NVT) ensemble possessed reasonable density. The LBCl and LBSCl glass models exhibited increased lithium ion diffusion, and the ions were found to travel longer distances with an increase in the chlorine content. According to the structural analyses, it was observed that chlorine ions primarily interacted with lithium ions rather than the network formers. Consequently, lithium ions that interacted with a higher amount of chlorine showed a moderate increase in mobility. In summary, the MLIP demonstrated reasonable accuracy in modeling chlorine-containing borate glasses and enabled the investigation of the effect of chlorine on electron conductivity. In contrast, the first sharp diffraction peaks in S(q) deviated from the experimental diffractions, suggesting that additional efforts are required to accurately model the middle-range structure of the glasses. © 2024 Author(s).

### 总序号 212 / 274｜RE212
- ZoteroKey: KQRQAT36
- 相关性等级: C
- 发表年份: 1996
- 作者: Vogt, M.C.; Shoemaker, E.L.; Turner, T.
- 标题: A trainable cermet gas microsensor technology using cyclic voltammetry and neural networks
- 期刊: Sensors and Actuators, B: Chemical
- DOI: 10.1016/S0925-4005(97)80098-6
- 摘要: Argonne National Laboratory (ANL) has been developing an economical, new type of gas microsensor to evaluate and demonstrate a new gas sensing technology. The device employs neural data processing to decipher the complex information made available by applying cyclic voltammetry to a rugged, miniature cermet (ceramic metallic) sensing device. The device has demonstrated the potential to address many industrial, safety, and environmental applications. The ANL system employs stepped cyclic voltammetry to produce electrical 'signatures' from a cermet sensor sandwich. The sensors are composed of four overlapping screen-printed thick-films built on a ceramic substrate with an incorporated platinum heating element built on the reverse side from the sensor. The first film is a nickel metal oxide layer that provides a reference source of ions for the sensing device. This is followed by a sandwich of two platinum catalytic electrode layers separated by a tungsten-stabilized bismuth oxide solid electrolyte layer. As a cyclic voltage is ramped across the upper and lower catalytic electrodes (through the solid electrolyte), gases react at the three phase gas/solid electrolyte/electrode boundary and cause a change in the measured ionic current flowing through the sensor. This associates a unique current-voltage profile with each gas species exposed to the sensor. This profile is then digitally sampled into a signature and computational neural networks are used to process the signature and train the sensor support electronics to identify and quantify the gas or mixture. The electrocatalytic (EC) multigas microsensor technology is still under development, but exhibits significant potential advantages over many other commercial gas-sensor technologies. The advantages of the EC microsensor approach are: (a) small size - current prototype microsensor is 2 x 3 x 0.1 mm; Supported by palm-sized micro-electronics package; (b) rugged cermet materials, suitable for high-temperature operation (100-500°C); © demonstrated 'flash' forced overheating (>500°C) to vaporize organic contaminants; (d) demonstrated multigas monitoring potential; (e) demonstrated proof-of-concept in detecting low ppm to high percent levels of O<inf>2</inf>, N<inf>2</inf>, CO<inf>2</inf>, CO, CH<inf>4</inf> (and other HCs), and NO; (f) flexible identification and quantification with neural data processing techniques; (g) flexible interfacing with programmable output. The ANL technology produces a 'smart' sensor through the use of a dedicated programmable microcontroller. It demonstrates a viable mechanism for a variety of gas monitoring and process control applications. The trainability of the device in specific environments, coupled with rugged construction materials and a powerful measurement technique, give the device the potential to overcome many of the limitations which have plagued other technologies.

### 总序号 213 / 274｜RE213
- ZoteroKey: LFPR2NIL
- 相关性等级: C
- 发表年份: 2025
- 作者: von Mentlen, J.-M.; Güngör, A.S.; Demuth, T.; Belz, J.; Plodinec, M.; Dutta, P.; Vizintin, A.; Porcar, L.; Volz, K.; Wood, V.; Prehal, C.
- 标题: Unraveling multiphase conversion pathways in lithium-sulfur batteries through cryo transmission electron microscopy and machine learning-assisted operando neutron scattering
- 期刊: ACS Nano
- DOI: 10.1021/acsnano.5c00536
- 摘要: Understanding the complex physicochemical processes in conversion-type batteries requires investigations across multiple length scales. Here, we present a methodological approach to examine Li-S batteries on the nanoscale by combining cryogenic transmission electron microscopy (cryoTEM) with operando small-angle neutron scattering (SANS). CryoTEM revealed discharge products with a biphasic structure consisting of nanocrystalline Li<inf>2</inf>S within an amorphous Li<inf>2</inf>S<inf>x</inf> matrix. Data analysis of complementary operando SANS measurements was accelerated by a convolutional neural network trained to predict scattering curves based on plurigaussian random fields, enabling comprehensive parameter space exploration for model fitting. Our findings are in line with disproportionation-driven deposition of Li<inf>2</inf>S<inf>2</inf> particles that agglomerate and partially reduce to Li<inf>2</inf>S via solid-state conversion. This challenges the conventional view of direct, stepwise electroreduction of polysulfides at the electrode-electrolyte interface. Overall, our multitechnique approach demonstrates the value of combining localized high-resolution imaging with time-resolved operando scattering measurements to understand complex electrochemical conversion pathways in next-generation energy storage systems. © 2025 The Authors. Published by American Chemical Society.

### 总序号 214 / 274｜RE214
- ZoteroKey: VIBUSMA3
- 相关性等级: D
- 发表年份: 2021
- 作者: Voter, A.F.
- 标题: High-throughput screening to identify inhibitors of SSB-protein interactions
- 期刊: Methods in molecular biology
- DOI: 
- 摘要: The bacterial single-stranded DNA-binding protein (SSB) uses an acidic C-terminal tail to interact with over a dozen proteins, acting as a genome maintenance hub. These SSB-protein interactions are essential, as mutations to the C-terminal tail that disrupt these interactions are lethal in Escherichia coli. While the roles of individual SSB-protein interactions have been dissected with mutational studies, small-molecule inhibitors of these interactions could serve as valuable research tools and have potential as novel antimicrobial agents. This chapter describes a high-throughput screening campaign used to identify inhibitors of SSB-protein interactions. A screen targeting the PriA-SSB interface from Klebsiella pneumoniae is presented as an example, but the methods may be adapted to target nearly any SSB interaction. © 2021, Springer Science+Business Media, LLC, part of Springer Nature.

### 总序号 215 / 274｜RE215
- ZoteroKey: IGL92TRE
- 相关性等级: D
- 发表年份: 2013
- 作者: Wan, C.J.; Zhu, L.-Q.; Zhou, J.M.; Shi, Y.; Wan, Q.
- 标题: Memory and learning behaviors mimicked in nanogranular SiO 2-based proton conductor gated oxide-based synaptic transistors
- 期刊: Nanoscale
- DOI: 10.1039/c3nr02987e
- 摘要: In neuroscience, signal processing, memory and learning function are established in the brain by modifying ionic fluxes in neurons and synapses. Emulation of memory and learning behaviors of biological systems by nanoscale ionic/electronic devices is highly desirable for building neuromorphic systems or even artificial neural networks. Here, novel artificial synapses based on junctionless oxide-based protonic/electronic hybrid transistors gated by nanogranular phosphorus-doped SiO<inf>2</inf>-based proton-conducting films are fabricated on glass substrates by a room-temperature process. Short-term memory (STM) and long-term memory (LTM) are mimicked by tuning the pulse gate voltage amplitude. The LTM process in such an artificial synapse is due to the proton-related interfacial electrochemical reaction. Our results are highly desirable for building future neuromorphic systems or even artificial networks via electronic elements. © 2013 The Royal Society of Chemistry.

### 总序号 216 / 274｜RE216
- ZoteroKey: MAGXP2NR
- 相关性等级: A
- 发表年份: 2024
- 作者: Wan, Z.; Chen, X.; Zhou, Z.; Zhong, X.; Luo, X.; Xu, D.
- 标题: Atom substitution of the solid-state electrolyte Li10GeP2S12 for stabilized all-solid-state lithium metal batteries
- 期刊: Journal of Energy Chemistry
- DOI: 10.1016/j.jechem.2023.09.001
- 摘要: Solid-state electrolyte Li<inf>10</inf>GeP<inf>2</inf>S<inf>12</inf> (LGPS) has a high lithium ion conductivity of 12 mS cm−1 at room temperature, but its inferior chemical stability against lithium metal anode impedes its practical application. Among all solutions, Ge atom substitution of the solid-state electrolyte LGPS stands out as the most promising solution to this interface problem. A systematic screening framework for Ge atom substitution including ionic conductivity, thermodynamic stability, electronic and mechanical properties is utilized to solve it. For fast screening, an enhanced model DopNetFC using chemical formulas for the dataset is adopted to predict ionic conductivity. Finally, Li<inf>10</inf>SrP<inf>2</inf>S<inf>12</inf> (LSrPS) is screened out, which has high lithium ion conductivity (12.58 mS cm−1). In addition, an enhanced migration of lithium ion across the LSrPS/Li interface is found. Meanwhile, compared to the LGPS/Li interface, LSrPS/Li interface exhibits a larger Schottky barrier (0.134 eV), smaller electron transfer region (3.103 Å), and enhanced ability to block additional electrons, all of which contribute to the stabilized interface. The applied theoretical atom substitution screening framework with the aid of machine learning can be extended to rapid determination of modified specific material schemes. © 2023 Science Press

### 总序号 217 / 274｜RE217
- ZoteroKey: W38W7UZQ
- 相关性等级: A
- 发表年份: 2020
- 作者: Wang, C.; Aoyagi, K.; Aykol, M.; Mueller, T.
- 标题: Ionic conduction through reaction products at the electrolyte-electrode interface in all-solid-state Li+batteries
- 期刊: ACS Applied Materials & Interfaces
- DOI: 10.1021/acsami.0c17285
- 摘要: All-solid-state lithium-ion batteries have attracted significant research interest for providing high power and energy densities with enhanced operational safety. Despite the discoveries of solid electrolyte materials with superionic conductivities, it remains a challenge to maintain high rate capability in all-solid lithium-ion batteries in long-term operation. The observed rate degradation has been attributed to reactivity and resistance at the electrode-electrolyte interfaces. We examine interfaces formed between eight electrolytes including garnet, LiPON, and Li10GeP2S12 (LGPS) and seven electrode materials including an NCM cathode and a metallic Li anode and identify the most rapid lithium-ion diffusion pathways through metastable arrangements of product phases that may precipitate out at each interface. Our analysis accounts for possible density functional theory (DFT) error, metastability, and finite-temperature effects by statistically sampling thousands of possible phase diagrams for each interface. The lithium-ion conductivities in the product phases at the interface are evaluated using machine-learned interatomic potentials trained on the fly. In nearly all electrode-electrolyte interfaces we evaluate, we predict that lithium-ion conduction in the product phases making up the interphase region becomes the rate-limiting step for battery performance. © 2020 American Chemical Society.

### 总序号 218 / 274｜RE218
- ZoteroKey: DZ9AL83I
- 相关性等级: A
- 发表年份: 2021
- 作者: Wang, C.; Aoyagi, K.; Mueller, T.
- 标题: Computational design of double-layer cathode coatings in all-solid-state batteries
- 期刊: Journal of Materials Chemistry A
- DOI: 10.1039/d1ta04987a
- 摘要: All-solid-state lithium-ion batteries have great potential for improved energy and power density compared to conventional lithium-ion batteries. With extensive research efforts devoted to the development of inorganic superionic conductors, lithium thiophosphates stand out due to their high ionic conductivity and room-temperature processability. However battery rate performance still suffers from increased impedance attributed to the interfacial reactions between thiophosphate electrolyte and oxide electrodes. Stabilizing the interfaces with a protective coating layer has been proposed as a solution to the interfacial problem, but it is rare for a material to simultaneously exhibit fast ionic conductivity and chemical stability at battery interfaces. Here, we propose a double-layer coating design comprising a sulfide-based layer adjacent to the thiophosphate electrolyte accompanied by a layer that is stable against the oxide cathode. Based on a high-throughput thermodynamic stability screen and active learning molecular dynamics simulations, we identify several sulfide + halide couples that potentially outperform the known coating materials in interfacial stability as well as ionic conductivity. Several halides we identify have been recently identified as novel solid electrolyte candidates. We highlight the integration of room-temperature fast ionic conductors Li<inf>5</inf>B<inf>7</inf>S<inf>13</inf>(137 mS cm−1), Li<inf>7</inf>Y<inf>7</inf>Zr<inf>9</inf>S<inf>32</inf>(6.5 mS cm−1), and Li(TiS<inf>2</inf>)<inf>2</inf>(0.0008 mS cm−1) which potentially reduces interfacial reactivity with minor loss of charge transfer rate through the thiophosphate electrolyte. © The Royal Society of Chemistry 2021.

### 总序号 219 / 274｜RE219
- ZoteroKey: LLPQP5B7
- 相关性等级: A
- 发表年份: 2020
- 作者: Wang, C.; Aoyagi, K.; Wisesa, P.; Mueller, T.
- 标题: Lithium ion conduction in cathode coating materials from on-the-fly machine learning
- 期刊: Chemistry of Materials
- DOI: 10.1021/acs.chemmater.9b04663
- 摘要: The performance of solid-state lithium ion batteries can be improved through the use of interfacial coating materials, but computationally identifying materials with sufficiently high lithium-ion conductivity can be challenging. Methods such as ab initio molecular dynamics that work well for superionic conductors can be prohibitively expensive when used on materials that conduct lithium ions less well but are still suitable for use as interfacial coatings. We demonstrate a way to address this problem using machine-learned interatomic potentials models in the form of moment tensor potentials. To prevent the potentials from significantly deviating from density functional theory calculations, we use molecular dynamics simulations coupled with on-the-fly machine learning. This approach increases the efficiency of the calculations by 7 orders of magnitude compared to purely ab initio molecular dynamics, significantly reducing the uncertainty in calculated migration energies and improving agreement with experimentally determined activation energies. Using this approach, we identify two particularly promising materials for use as coatings in batteries as well as several others that are candidates for doping-enhanced ionic conduction. © 2020 American Chemical Society.

### 总序号 220 / 274｜RE220
- ZoteroKey: JH9EKS4A
- 相关性等级: B
- 发表年份: 2024
- 作者: Wang, C.; Jing, Y.; Zhu, D.; Xin, H.L.
- 标题: Atomic origin of chemomechanical failure of layered cathodes in all-solid-state batteries
- 期刊: Journal of the American Chemical Society
- DOI: 10.1021/jacs.4c02198
- 摘要: The ever-increasing demand for safety has thrust all-solid-state batteries (ASSBs) into the forefront of next-generation energy storage technologies. However, the atomic mechanisms underlying the failure of layered cathodes in ASSBs, as opposed to their counterparts in liquid electrolyte-based lithium-ion batteries (LIBs), have remained elusive. Here, leveraging artificial intelligence-enhanced super-resolution electron microscopy, we unravel the atomic origins dictating the chemomechanical degradation of technologically crucial high-Ni layered oxide cathodes in ASSBs. We reveal that the coupling of surface frustration and interlayer-shear-induced phase transformation exacerbates the chemomechanical breakdown of layered cathodes. Surface frustration, a phenomenon previously unobserved in liquid electrolyte-based LIBs, emerges through electrochemical processes involving surface nanocrystallization coupled with rock salt transformation. Simultaneously, delithiation-induced interlayer shear yields the formation of chunky O1 phases and intricate interfaces/transition motifs, distinct from scenarios observed in liquid electrolyte-based LIBs. Bridging the knowledge gap between the failure mechanisms of layered cathodes in solid-state electrolytes and conventional liquid electrolytes, our study provides unprecedented atomic-scale insights into the degradation pathways of layered cathodes in ASSBs. © 2024 American Chemical Society

### 总序号 221 / 274｜RE221
- ZoteroKey: GLJY7ZCC
- 相关性等级: D
- 发表年份: 2025
- 作者: Wang, C.; Wan, Y.; Tang, Y.; Xu, Z.; Yang, H.; Wang, W.; Wu, M.; Lu, Y.; Hu, H.
- 标题: A high-throughput ion siphon neutralizing space charge layer towards high-rate ultrastable zinc anode chemistry
- 期刊: Nano Energy
- DOI: 10.1016/j.nanoen.2025.111513
- 摘要: Space charge layer (SCL) usually aggravates Zn dendrite growth and side reactions, greatly shortening lifespan of Zn anode in aqueous electrolytes, especially under high-rate operation. Traditional interfacial functional layers, despite efficacy in inhibiting dendrites and side reactions, usually cause extra electrochemical polarization due to the failure to neutralize the SCL. Herein, we initiate an electron sponge-based solid electrolyte interphase (SEI) with redox activity to solve this issue. During Zn plating/stripping, this SEI functions as a high-throughput “ion siphon” between bulk electrolyte and anode/electrolyte interface, remarkably neutralizing the negative effect of SCL. In situ Raman spectroscopy, distribution of relaxation times (DRT), and phase-field simulations strongly corroborate the “ion siphon” functionality, which is realized by adding only 2 mM K<inf>6</inf>V<inf>10</inf>O<inf>28</inf>·9 H<inf>2</inf>O (KVO) into ZnSO<inf>4</inf> electrolytes. Consequently, symmetrical Zn cells with redox SEIs displays evidently lowered polarization at high rates and long-term cyclability (over 1200 h at 10 mA cm−2/1 mA h cm−2). Zn-ion hybrid capacitor (ZIHC) assembled with activated carbon (cathode) delivers 2-fold higher capacity than that in ZnSO<inf>4</inf> electrolytes at 10 A g−1, with a 92.4 % retention after 80000 cycles. This work unlocks redox SEI as high-throughput “ion siphon” to neutralize SCL, which could apply to other aqueous metal-based energy-storage systems. © 2025 Elsevier Ltd

### 总序号 222 / 274｜RE222
- ZoteroKey: EJ8ZNS4Q
- 相关性等级: C
- 发表年份: 2025
- 作者: Wang, C.; Wu, C.; Yi, J.; Su, X.; Cao, X.; Zhang, K.
- 标题: Study in a novel lithium-ion semi-solid-state batteries: specific equivalent circuit modeling and improved SOC estimation method
- 期刊: International Journal of Electrochemical Science
- DOI: 10.1016/j.ijoes.2025.101001
- 摘要: Semi-solid-state batteries (SSSBs) combine the high safety and energy density of solid-state batteries with the superior conductivity and longevity of liquid-state batteries. This paper presents a novel SSSB and introduces a targeted modeling and state of charge (SOC) estimation method for its optimization. Initially, by analyzing the internal structure and interfacial properties, the SSSB's advantages over liquid-state and all-solid-state batteries are highlighted. Subsequently, electrochemical impedance spectroscopy and offline parameter identification techniques are employed to construct a specific equivalent circuit model (ECM) that incorporates the unique interfacial properties of the SSSB. This step ensures that the model accurately reflects the battery's behavior under various conditions. Building on this foundation, an improved SOC correction method for end-of-discharge SOC correction is proposed. Based on the SOC estimation results from the extended Kalman filter and the backpropagation neural network (BPNN), a second-layer BPNN is further employed for model training. It trains on discharge data prior to the deviation of EKF's end-of-discharge SOC estimation and corrects the terminal SOC, ensuring cost-effectiveness and timeliness. Finally, experimental validation demonstrates the effectiveness of this method in enhancing the accuracy and robustness of end-of-discharge SOC estimation for the SSSB. This work contributes to the development and application of lithium-ion SSSBs. © 2025 The Authors

### 总序号 223 / 274｜RE223
- ZoteroKey: SCXGULST
- 相关性等级: B
- 发表年份: 2022
- 作者: Wang, F.; Cheng, J.
- 标题: Unraveling the origin of reductive stability of super-concentrated electrolytes from first principles and unsupervised machine learning
- 期刊: Chemical Science
- DOI: 10.1039/d2sc04025e
- 摘要: Developing electrolytes with excellent electrochemical stability is critical for next-generation rechargeable batteries. Super-concentrated electrolytes (SCEs) have attracted great interest due to their high electrochemical performances and stability. Previous studies have revealed changes in solvation structures and shifts in lowest unoccupied molecular orbitals from solvents to anions, promoting the formation of an anion-derived solid-electrolyte-interphase (SEI) in SCE. However, a direct connection at the atomic level to electrochemical properties is still missing, hindering the rational optimization of electrolytes. Herein, we combine ab initio molecular dynamics with the free energy calculation method to compute redox potentials of propylene carbonate electrolytes at a range of LiTFSI concentrations, and moreover employ an unsupervised machine learning model with a local structure descriptor to establish the structure-property relations. Our calculation indicates that the network of TFSI− in SCE not only helps stabilize the added electron and renders the anion more prone to reductive decomposition, but also impedes the solvation of F− and favors LiF precipitation, together leading to effective formation of protective SEI layers. Our work provides new insights into the solvation structures and electrochemistry of concentrated electrolytes which are essential to electrolyte design in batteries. © 2022 The Royal Society of Chemistry.

### 总序号 224 / 274｜RE224
- ZoteroKey: EAMAGT6X
- 相关性等级: A
- 发表年份: 2022
- 作者: Wang, J.; Panchal, A.A.; Sai Gautam, G.; Canepa, P.
- 标题: The resistive nature of decomposing interfaces of solid electrolytes with alkali metal electrodes
- 期刊: Journal of Materials Chemistry A
- DOI: 10.1039/d2ta02202h
- 摘要: A crucial ingredient in lithium (Li) and sodium (Na)-ion batteries (LIBs and NIBs) is the electrolyte. The use of Li metal (Na metal) as the anode in liquid electrolyte LIBs (NIBs) is constrained by several issues including thermal runaway, flammability, electrolyte leakage, and limited chemical stability. Considerable effort has been devoted toward the development of solid electrolytes (SEs) and all-solid-state batteries, which are presumed to mitigate some of the issues of Li metal (Na metal) in contact with flammable liquid electrolytes. However, most SEs, such as Li<inf>3</inf>PS<inf>4</inf>, Li<inf>6</inf>PS<inf>5</inf>Cl and Na<inf>3</inf>PS<inf>4</inf> readily decompose against the highly reducing Li-metal and Na-metal anodes. Using first-principles calculations we elucidate the stability of more than 20 solid‖solid interfaces formed between the decomposition products of Li<inf>3</inf>PS<inf>4</inf>, Li<inf>6</inf>PS<inf>5</inf>Cl (and Na<inf>3</inf>PS<inf>4</inf>) against the Li-metal (Na-metal) electrode. We suggest that the work of adhesion needed to form a heterogenous interface is an important descriptor to quantify the stability of interfaces. Subsequently, we clarify the atomistic origins of the resistance to Li-ion transport at interfaces of the Li-metal anode and selected decomposition products (Li<inf>3</inf>P, Li<inf>2</inf>S and LiCl) of SEs, via a high-fidelity machine learning potential. Utilising an machine learning potential enables nano-second-long molecular dynamics simulations on ‘large’ interface models (here with 8320 atoms), but with similar accuracy to first-principles approaches. Our simulations demonstrate that the interfaces formed between Li metal and argyrodite (e.g., Li<inf>6</inf>PS<inf>5</inf>Cl) decomposition products are resistive to Li-ion transport. The implications of this study are important since binary compounds are commonly found in the vicinity of the Li(Na) metal anode upon chemical and/or electrochemical decomposition of ternary and quaternary SEs. © 2022 The Royal Society of Chemistry.

### 总序号 225 / 274｜RE225
- ZoteroKey: 4795JMZI
- 相关性等级: D
- 发表年份: 2022
- 作者: Wang, N.; Zhang, Y.; Yuan, J.; Hu, L.; Sun, M.; Li, Z.; Yao, X.; Weng, X.; Jia, C.
- 标题: A synergistic strategy of organic molecules introduced a high Zn2+flux solid electrolyte interphase for stable aqueous zinc-ion batteries
- 期刊: ACS Applied Materials & Interfaces
- DOI: 10.1021/acsami.2c12118
- 摘要: Aqueous rechargeable zinc-ion batteries (ARZIBs) are considered as attractive candidates for the next generation of high-safety and low-cost energy storage in large-scale power grids. However, challenges such as the dendrites and the corrosion on the zinc (Zn) surface result in short battery life and low reversibility of Zn plating/stripping. In this work, a method of preconditioning of a zinc anode in hybrid electrolytes (based on poly(ethylene glycol)-200 and H<inf>2</inf>O) to form a solid electrolyte interphase (SEI) that prevents anode corrosion and dendrites is proposed. Though surface composition analysis and density functional theory calculation, this SEI has dense organic and inorganic components due to the induction of organic molecules and anions and has rapid kinetic and high-throughput properties for the transport of zinc ions. As a result, the SEI-modified Zn anode can maintain a low-voltage hysteresis stable cycle for more than 1600 h in aqueous electrolyte. The anode also exhibits impressive reversibility with a high Coulomobic efficiency of 99.23% over 1300 cycles. Furthermore, the ARZIB encapsulated by this anode and Mn-doped V<inf>6</inf>O<inf>13</inf>cathode enables an outstanding electrochemical stability (181.8 mAh g-1after 800 cycles at room temperature, 102.2 mAh g-1after 1000 cycles at -15 °C). This work provides an intriguing idea for the stability maintenance of the anode for ARZIBs or other metal-ion batteries. © 2022 American Chemical Society. All rights reserved.

### 总序号 226 / 274｜RE226
- ZoteroKey: VUHTD3KF
- 相关性等级: C
- 发表年份: 2026
- 作者: Wang, R.; Chen, L.; Xu, J.; Yuan, F.; Han, J.; Li, Z.; Li, Z.; Zhang, Y.; Li, P.; Zhang, L.; Lu, Z.
- 标题: Multimodal deep learning with time-frequency health features for battery SOH and RUL prediction
- 期刊: Journal of Energy Chemistry
- DOI: 10.1016/j.jechem.2025.09.018
- 摘要: This study proposes a multimodal deep learning framework for joint prediction of the state of health (SOH) and remaining useful life (RUL) of lithium-ion batteries. Twelve representative impedance features—covering charge-transfer resistance, solid electrolyte interface (SEI) layer impedance, and ion diffusion—are extracted from electrochemical impedance spectroscopy (EIS) and combined with short voltage/current segments to form a compact, interpretable feature set. A residual multi-layer perceptron (ResMLP) is employed for SOH regression, and a temporal convolutional network with attention (TCN-Attention) is used for RUL estimation. Lifetime experiments on two battery types with different chemistries and form factors, evaluated through three rounds of paired cross-validation, validate the approach. Results show that the proposed features significantly reduce dimensionality and computational cost while substantially lowering SOH error, achieving an average normalized root mean square error of 2.3 %. The RUL prediction reaches an average error of 14.8 %. Overall, the framework balances interpretability, robustness, and feasibility, providing a practical solution for battery management systems (BMS) monitoring and life prediction. © 2025 Science Press

### 总序号 227 / 274｜RE227
- ZoteroKey: 8WFM78ED
- 相关性等级: A
- 发表年份: 2023
- 作者: Wang, Y.; Liu, J.; Du, P.-H.; Sun, Z.; Sun, Q.
- 标题: Screening topological quantum cathode materials for K-ion batteries by graph neural network and first-principles calculations
- 期刊: ACS Applied Energy Materials
- DOI: 10.1021/acsaem.3c00438
- 摘要: Among the key parts of metal-ion batteries, cathode materials significantly affect the energy density and cycling stability. However, due to the large size of K+, not much progress has been made on cathode materials for K-ion batteries (KIBs). In this study, using the Atomistic Line Graph Neural Network and first-principles calculations, for the first time we screen cathode materials for KIBs from 7385 topological quantum materials with high electronic conductivity and reversible capacity. The experimentally synthesized K<inf>2</inf>MnS<inf>2</inf> is discovered to have a reversible capacity of 203.8 mAh/g, an energy density of 564.5 Wh/kg, a small volume change of 6.4%, and multiple channels for K+ transport with fast dynamics. Furthermore, K<inf>2</inf>MnS<inf>2</inf> shows high electrochemical interface stability with the reported solid electrolytes of K<inf>4</inf>V<inf>2</inf>O<inf>7</inf>, and K<inf>3</inf>NbP<inf>2</inf>O<inf>9</inf>. These findings suggest that topological quantum materials expand the design space of battery cathodes. © 2023 American Chemical Society.

### 总序号 228 / 274｜RE228
- ZoteroKey: 26U3J5IC
- 相关性等级: A
- 发表年份: 2025
- 作者: Wang, Y.; Shi, J.; Gao, H.; Wang, M.-S.; Lin, C.
- 标题: Study of void evolution in lithium solid-state batteries: integrating high-throughput phase-field modeling, experimental validation, and machine learning
- 期刊: Advanced Energy Materials
- DOI: 10.1002/aenm.202501616
- 摘要: This study develops a coupled mechanical-electrochemical multiphase-field model to describe the evolution of interface voids during the discharge of solid-state lithium batteries. The model accounts for void collapse induced by the viscoplastic flow of lithium metal under stacking forces and incorporates the microscopic mechanisms of vacancy formation, diffusion, and aggregation, revealing the relationship between vacancy accumulation and void growth. It also accurately captures the effect of stress on vacancy aggregation. Using the Butler-Volmer equation, the study explores the dynamic shrinkage of voids during the electrochemical stripping process at the interface. Based on this model, the synergistic effects of stacking force and external current on void formation and evolution are systematically examined. Additionally, high-throughput phase-field simulations, experimental validation, and machine learning techniques are employed to analyze void growth patterns in different electrolyte materials under varying operating conditions. The results show that in the Li-LLZO system, void growth is primarily influenced by the combined effects of stacking pressure and current density, whereas in the Li-Argyrodite system, stacking pressure plays a more dominant role. These findings deepen the understanding of void evolution in solid-state batteries and provide a quantitative foundation for optimizing battery operation and enhancing interface stability. © 2025 Wiley-VCH GmbH.

### 总序号 229 / 274｜RE229
- ZoteroKey: 7USLQ385
- 相关性等级: C
- 发表年份: 2020
- 作者: Wang, Y.; Sun, X.-R.; Xiao, R.; Chen, L.
- 标题: Computational screening of doping schemes for LiTi2(PO4)3 as cathode coating materials
- 期刊: Chinese Physics B
- DOI: 10.1088/1674-1056/ab7186
- 摘要: In all-solid-state lithium batteries, the impedance at the cathode/electrolyte interface shows close relationship with the cycle performance. Cathode coatings are helpful to reduce the impedance and increase the stability at the interface effectively. LiTi<inf>2</inf>(PO<inf>4</inf>)<inf>3</inf> (LTP), a fast ion conductor with high ionic conductivity approaching 10-3 S⋅cm-1, is adopted as the coating materials in this study. The crystal and electronic structures, as well as the Li+ ion migration properties are evaluated for LTP and its doped derivatives based on density functional theory (DFT) and bond valence (BV) method. Substituting part of Ti sites with element Mn, Fe, or Mg in LTP can improve the electronic conductivity of LTP while does not decrease its high ionic conductivity. In this way, the coating materials with both high ionic conductivities and electronic conductivities can be prepared for all-solid-state lithium batteries to improve the ion and electron transport properties at the interface. © 2020 Chinese Physical Society and IOP Publishing Ltd.

### 总序号 230 / 274｜RE230
- ZoteroKey: IYE3VMIK
- 相关性等级: A
- 发表年份: 2022
- 作者: Wang, Y.; Ye, L.; Chen, X.; Li, X.
- 标题: A two-parameter space to tune solid electrolytes for lithium dendrite constriction
- 期刊: JACS Au
- DOI: 10.1021/jacsau.2c00009
- 摘要: Li dendrite penetration, and associated microcrack propagation, at high current densities is one main challenge to the stable cycling of solid-state batteries. The interfacial decomposition reaction between Li dendrite and a solid electrolyte was recently used to suppress Li dendrite penetration through a novel effect of "dynamic stability". Here we use a two-parameter space to classify electrolytes and propose that the effect may require the electrolyte to occupy a certain region in the space, with the principle of delicately balancing the two property metrics of a sufficient decomposition energy with the Li metal and a low critical mechanical modulus. Furthermore, in our computational prediction prepared using a combination of high-throughput computation and machine learning, we show that the positions of electrolytes in such a space can be controlled by the chemical composition of the electrolyte; the compositions can also be attained by experimental synthesis using core-shell microstructures. The designed electrolytes following this principle further demonstrate stable long cycling from 10 000 to 20 000 cycles at high current densities of 8.6-30 mA/cm2in solid-state batteries, while in contrast the control electrolyte with a nonideal position in the two-parameter space showed a capacity decay that was faster by at least an order of magnitude due to Li dendrite penetration. © 2022 American Chemical Society. All rights reserved.

### 总序号 231 / 274｜RE231
- ZoteroKey: 3CMH7Z6M
- 相关性等级: B
- 发表年份: 2023
- 作者: Wang, Y.; Ye, L.; Fitzhugh, W.; Chen, X.; Li, X.
- 标题: Interface coating design for dynamic voltage stability of solid-state batteries
- 期刊: Advanced Energy Materials
- DOI: 10.1002/aenm.202302288
- 摘要: Intrinsic or interface thermodynamic voltage windows of solid electrolytes are often narrower than the operational voltage range needed by a full battery, thus various interface decomposition reactions can happen in a practical solid-state battery. Experimentally, it is found that a proper battery design utilizing the reactions can lead to a dynamic evolution from interface instability to stability, giving the so-called dynamic voltage stability for advanced battery performance. Here, first the state-of-the-art understanding is articulated about how the dynamic voltage stability should be interpreted in physical picture and treated in computation, emphasizing the potential importance of nonequilibrium reaction pathways. The constrained ensemble computational approach is further applied across most types of solid-state electrolytes to systematically evaluate and compare their dynamic stability voltage windows in response to the mechanical constriction effect. High-throughput calculations are used to search for coating materials for different interfaces between sulfide, halide, and oxide electrolytes and typical cathode materials with enhanced dynamic voltage stability. A comparison with experiment is given to highlight the value of these computational predictions. © 2023 Wiley-VCH GmbH.

### 总序号 232 / 274｜RE232
- ZoteroKey: UW8IIDLD
- 相关性等级: B
- 发表年份: 2025
- 作者: Wang, Z.; Chow, M.-Y.
- 标题: Battery modeling of SEI and metal dendrite growth: a transmission line circuit framework with genetic algorithm-identified parameters
- 期刊: 
- DOI: 10.1109/ICIEA65512.2025.11149030
- 摘要: This paper proposes a transmission line circuit model with two critical incipient faults in lithium-ion batteries. The incipient faults include solid electrolyte interphase growth and metal dendrite growth. Key parameters governing the faults are identified using the genetic algorithm. The analysis of fault parameters reveals how the faults evolve with cycling. Validation results against the public dataset demonstrate the proposed model's capability to estimate the aging voltage with the mean relative error below 0.72%. © 2025 IEEE.

### 总序号 233 / 274｜RE233
- ZoteroKey: A6PV4AUN
- 相关性等级: A
- 发表年份: 2025
- 作者: Wu, J.; Yao, R.; Wang, K.; Sun, Z.; Wang, J.; Wang, Y.; Hu, J.; Xiong, S.
- 标题: Prior-knowledge-driven machine learning modeling for electro-chemo-mechanical failure of solid-state electrolyte
- 期刊: Journal of Energy Chemistry
- DOI: 10.1016/j.jechem.2025.07.039
- 摘要: The electro-chemo-mechanical mechanism is critical for understanding the initiation and propagation of lithium (Li) dendrites in solid-state lithium metal battery (SSLMB). Li dendrites often nucleate within surface defects in the solid-state electrolyte, leading to internal short circuits that hinder practical application of SSLMB. While conventional experimental and finite element methods provide valuable insights, they are often costly, time-consuming, and inefficient for capturing the complicated stress evolution inside solid-state electrolyte. In this study, we propose a novel machine learning strategy that integrates prior knowledge and physics-informed constraints to predict the von Mises stress distribution induced by the internal defects of solid-state electrolyte. High-quality training datasets generated using a multiphysics simulation framework and key findings from previous studies were incorporated as physics-guided constraints to enhance prediction reliability and physical consistency of machine learning models. By employing a modified UNet architecture with squeeze-and-excitation module, it demonstrates remarkably high accuracy in stress prediction and exhibits excellent robustness and generalization across a wide range of defect scenarios. This model allows us to efficiently obtain the electro-chemo-mechanical failure of solid-state electrolyte, thereby guiding microstructural modifications and facilitating the design of SSLMB for practical applications. © 2025 Science Press

### 总序号 234 / 274｜RE234
- ZoteroKey: VAFE328Y
- 相关性等级: B
- 发表年份: 2024
- 作者: Wu, S.; Li, H.
- 标题: Developing a general pretrained multimodal battery model with small parameters based on semantic detection
- 期刊: Energy Storage Science and Technology
- DOI: 10.19799/j.cnki.2095-4239.2024.0092
- 摘要: The advent of ChatGPT signifies the birth of a new scientific research paradigm centered around "pretraining+fine-tuning". Companies such as OpenAI will lead the path toward artificial general intelligence (AGI) models. This indicates that artificial intelligence can surpass human intelligence and solve universal problems. AGI represents a model that is not designed for solving specific problems and even has the ability of self-learning. However, ChatGPT and other models still use texts combined with images as inputs. For a battery system, text information is less and most data as input is multimodal, such as temperature and voltage-current curve. The results related to a battery include the state of the battery including its charge and health, remaining useful life, whether there is a turning point in battery performance diving, and even the assessment of secondary (gradient) use of the battery without previous data. This means that ChatGPT can also help solve the battery system problem; however, its method can involve extra and complex solutions for minor problems even if AGI may solve the current battery problems in the future. Simultaneously, AGI can have huge parameters that are not suitable for offline operation of electric vehicles. We anticipate that AGI for a battery must have its own language and understand the physical and chemical processes during the operation of the battery. If AGI for batteries can understand why batteries become bad for example the lithium dendrites, they should predict all types of battery including all solid state battery. This review discusses how to redesign a battery model, including character representation, data distribution, pretrained methods and strategies, and fine-tuning for various tasks. In addition, minor parameters for the model should be concentrated for offline prediction and under international conditions. We will introduce the stages, problems, and evaluation indexes for developing a pretrained multimodal battery general model with minor parameters based on semantic detection (PBGM). We also present the three-step development strategy in PBGM by the Institute of Physics, Chinese Academy of Sciences (PBGM-IOPCAS). © 2024 Editorial office of Energy Storage Science and Technology. All Rights Reserved.

### 总序号 235 / 274｜RE235
- ZoteroKey: UXABJBR3
- 相关性等级: A
- 发表年份: 2022
- 作者: Wu, W.; Wang, S.; Sun, Q.
- 标题: Topological quantum cathode materials for fast charging Li-ion battery identified by machine learning and first principles calculation
- 期刊: Advanced Theory and Simulations
- DOI: 10.1002/adts.202100350
- 摘要: Fast charging electrode materials require excellent ion conductivity as well as high and stable electrical conductivity. However, the main commercial cathode materials are semiconducting transition metal oxides suffering from low electrical conductivity, so cathode materials with good electrical conductivity are highly desirable. It is well-known that topological quantum materials (TQMs) can exhibit robust electrical conductivity, thus providing a promising solution to this problem. The key question becomes which TQMs can have high ionic conductivity. Herein, such topological quantum cathode materials for fast charging Li-ion battery are identified by using machine learning combined with first-principle calculation, where the supervised regression models are trained for diffusion energy barrier prediction. Among 7385 TQMs, 20 materials are found to have a diffusion energy barrier less than 1.0 eV. Especially, LiMnAs exhibits a reversible capacity of 195.9 mAh g−1, higher than that of commercial cathodes while with comparable diffusion energy barrier. Furthermore, LiMnAs shows high interface stability with selected solid lithium metal oxides electrolytes. This study not only opens a new path to developing novel cathode materials, but also expands the applications of TQMs. © 2021 Wiley-VCH GmbH.

### 总序号 236 / 274｜RE236
- ZoteroKey: HEYBYRIR
- 相关性等级: D
- 发表年份: 2025
- 作者: Wu, Z.; Wang, H.; Zhang, Y.
- 标题: Mechanism-traced diagnosis of lithium inventory loss for lithium-ion batteries using physics-driven machine learning
- 期刊: Energy
- DOI: 10.1016/j.energy.2025.138936
- 摘要: During the use of lithium-ion batteries, the loss of lithium inventory (LLI) is a primary cause of performance degradation. However, identifying the root causes of LLI and quantifying the associated mechanisms remain challenging because of the complexity of the physicochemical processes in batteries. This paper presents a diagnostic framework to trace the fundamental mechanisms of LLI by integrating physics-based modelling and machine learning. A coupled electrochemical degradation model is developed to generate synthetic ageing data covering the entire battery lifetime. Physics-informed features are extracted as battery internal ageing indicators. A Gaussian process regression model is then developed to connect the extracted features and different LLIs caused by solid electrolyte interphase growth, lithium plating, and the loss of active material (LAM) induced by stress. The method is evaluated against experimental data from commercial NMC811/C-Si batteries cycled at different temperatures (10 °C, 25 °C, and 40 °C) and state-of-charge (SOC) profiles (0–100 % and 70–85 %). The estimating errors of the battery mechanism-originated LLIs remain at 2 % in most scenarios. Further analysis of the battery degradation evolution under different cycling conditions reveals that LAM-induced LLI can be alleviated via battery cycling within partial SOC ranges. This physics-driven machine learning method enables accurate mechanism-level diagnosis of LLI in ageing batteries under operational conditions and holds potential for the management of battery life. © 2025 Elsevier Ltd

### 总序号 237 / 274｜RE237
- ZoteroKey: STMZBS5Q
- 相关性等级: D
- 发表年份: 2025
- 作者: Xia, F.; Dong, Q.; Xia, L.; An, Z.; Xia, Z.; Gong, C.
- 标题: Health state estimation of retired batteries based on physical constraints
- 期刊: Engineering Applications of Artificial Intelligence
- DOI: 10.1016/j.engappai.2025.112390
- 摘要: With the growing use of retired lithium-ion batteries, accurately monitoring their health status has become increasingly important. This study proposed a method to estimate the health of retired batteries by embedding their capacity degradation characteristics directly into the loss function of a Bidirectional Long Short-Term Memory (BiLSTM) network, combined with a Physically Informed Neural Network (PINN) model. The model is developed by incorporating the dynamics of the solid electrolyte interface (SEI) membrane, which evolves as the lithium-ion poles of the retired battery move. By combining these dynamics with the governing equations of motion, a partial differential equation (PDE) is derived. This approach integrates physical constraints, data-driven learning, and PDEs into a composite loss function. The proposed method is validated on two different datasets under varying operating temperatures. The results show that the PINN-BiLSTM model achieves a Root Mean Square Percentage Error (RMSPE) of 0.024, representing a 9.67 % improvement over the PINN-LSTM. This adaptive PINN method offers highly accurate health state predictions across temperature variations, thus supporting the sustainable use of retired batteries in secondary applications and helping to mitigate energy scarcity. © 2025

### 总序号 238 / 274｜RE238
- ZoteroKey: IJGQATF3
- 相关性等级: D
- 发表年份: 2024
- 作者: Xia, H.; Zan, L.; Dong, H.; Wei, Y.; Yu, Y.; Shu, J.; Zhang, J.-N.; Shan, C.-X.
- 标题: Work-function effect of Ti3C2/Fe-N-C inducing solid electrolyte interphase evolution for ultra-stable sodium storage
- 期刊: Nano Research
- DOI: 10.1007/s12274-024-6693-3
- 摘要: In the quest to enhance the efficiency of sodium-ion batteries, the dynamics of solid electrolyte interphase (SEI) formation are of paramount importance. The SEI layer’s integrity is integral to the charge–discharge efficiency and the overall longevity of the battery. Herein, a novel two-dimensional Ti<inf>3</inf>C<inf>2</inf> fragments enmeshed on iron-nitrogen-carbon (Fe-N-C) nanosheets (Ti<inf>3</inf>C<inf>2</inf>/Fe-N-C) has been synthesized. This electrode features a matrix which has been shown to expedite SEI layer formation through the facilitation of selective anion adsorption, thus augmenting battery performance. Density functional theory calculation reveals that the SEI evolution energy of NaPF<inf>6</inf> at the Ti<inf>3</inf>C<inf>2</inf>/Fe-N-C interface is 0.81 eV, significantly lower than the Ti<inf>3</inf>C<inf>2</inf> (1.23 eV). This process is driven by the electron transportation from Ti<inf>3</inf>C<inf>2</inf> to Fe-N-C substrate, facilitated by their work-function difference, leading to the formation of ferromagnetic Fe species, which possesses Fe 3d d<inf>xz</inf>d<inf>yz</inf>d<inf>z<inf>2</inf></inf> orbitals and undergoes hybridization with the π and σ orbitals of NaF, creating a key intermediate during charging. This process diminishes the antibonding energy and attenuates the orbital interaction with NaF, thus reducing the activation energy and improving the SEI formation reaction kinetics. Consequently, it leads to the creation of multi-interface SEI characterized by high-throughput ion transport and an efficient reaction network. © Tsinghua University Press 2024.

### 总序号 239 / 274｜RE239
- ZoteroKey: BBJ9MWLG
- 相关性等级: B
- 发表年份: 2025
- 作者: Xiao, B.; Zhang, X.; Xu, L.; Wu, X.; Li, J.; Chen, Z.
- 标题: Identifying novel lithium superionic conductors using a high-throughput screening model based on structural parameters
- 期刊: Advanced Functional Materials
- DOI: 10.1002/adfm.202507834
- 摘要: As the key component in solid-state batteries, Li superionic conductors ought to exhibit high ionic conductivities (>10−4 S cm−1) at room temperature (σ<inf>RT</inf>). However, identifying such materials is a grand challenge due to the limited number of known candidates and the difficulty of predicting σ<inf>RT</inf> with both efficiency and accuracy. Herein, a high-throughput screening model is developed that requires only two easily accessible parameters: the diameter of Li-ion diffusion path (D<inf>path</inf>) and the dimension of Li-ion network (D<inf>Li</inf>). This model successfully identifies Li superionic conductors from 132 experimentally available Li-ion conductors. Using this approach, 13 new candidates are screened out of the 21 686 Li-containing materials from the Materials Project, and their Li superionic conductivity is confirmed by first-principle molecular dynamics simulations. Notably, two N-containing materials (i.e., Li<inf>6.5</inf>Ta<inf>0.5</inf>W<inf>0.5</inf>N<inf>4</inf> and Li<inf>6.5</inf>Nb<inf>0.5</inf>W<inf>0.5</inf>N<inf>4</inf>) are identified, enriching the rare N-based Li superionic conductor family, while Li<inf>2</inf>Mo<inf>3</inf>S<inf>4</inf> achieves the highest conductivity of 6.24 × 10−2 S cm−1 due to its unique structure of interconnected Mo<inf>6</inf>O<inf>8</inf> clusters, providing a robust and optimal diffusion path. Li<inf>6.5</inf>Ta<inf>0.5</inf>W<inf>0.5</inf>N<inf>4</inf>, Li<inf>6.5</inf>Nb<inf>0.5</inf>W<inf>0.5</inf>N<inf>4</inf>, and Li<inf>7</inf>PSe<inf>6</inf> have been identified as promising solid-state electrolytes for use at the anode interface for the solid-state Li-ion batteries, while Li<inf>10</inf>X(PS<inf>6</inf>)<inf>2</inf> (X = Si, Ge, or Sn), Li<inf>2</inf>Mn<inf>0.75</inf>Ta<inf>0.5</inf>Sn<inf>0.5</inf>S<inf>4</inf>, and Li<inf>2</inf>Zn<inf>0.5</inf>TaS<inf>4</inf> are suitable for the cathode interface. This work not only proposes a highly effective and accurate screening model for exploring Li superionic conductors but also provides several new frameworks for designing systems with ultrahigh σ<inf>RT</inf> values. © 2025 Wiley-VCH GmbH.

### 总序号 240 / 274｜RE240
- ZoteroKey: 3UA8VJ94
- 相关性等级: B
- 发表年份: 2019
- 作者: Xiao, Y.; Miara, L.J.; Wang, Y.; Ceder, G.
- 标题: Computational screening of cathode coatings for solid-state batteries
- 期刊: Joule
- DOI: 10.1016/j.joule.2019.02.006
- 摘要: Solid-state batteries are on the roadmap for commercialization as the next generation of batteries because of their potential for improved safety, power density, and energy density compared with conventional Li-ion batteries. However, the interfacial reactivity and resulting resistance between the cathode and solid-state electrolyte (SSE) lead to deterioration of cell performance. Although reduction of the cathode/SSE interfacial impedance can be achieved using cathode coatings, optimizing their compositions remains a challenge. In this work, we employ a computational framework to evaluate and screen Li-containing materials as cathode coatings, focusing on their phase stability, electrochemical and chemical stability, and ionic conductivity. From this tiered screening, polyanionic oxide coatings were identified as exhibiting optimal properties, with LiH<inf>2</inf>PO<inf>4</inf>, LiTi<inf>2</inf>(PO<inf>4</inf>)<inf>3</inf>, and LiPO<inf>3</inf> being particularly appealing candidates. Some lithium borates exhibiting excellent (electro)chemical stability at various interfaces are also highlighted. These results highlight the promise of using optimized polyanionic materials as cathode coatings for solid-state batteries. The flammability of organic liquid electrolytes in Li-ion batteries is a serious safety risk. Solid-state batteries (SSBs) replace the liquid with an inorganic solid, dramatically improving the safety. Unfortunately, solid-solid contacts at the cathode/electrolyte interface are often unstable, leading to high interfacial impedance that grows during operation. Buffering this interface with another layer effectively improves stability; however, optimized buffer materials have not been found by previous research. This work develops and uses a computational framework to screen a wide range of chemistries for use as buffer layers between oxide cathodes and sulfide solid electrolytes and identifies the key factors such as Li content and oxygen bonding covalency that affect the stability of these materials. Many of these materials are polyanionic oxides that substantially outperform conventional oxide buffers. Our work provides guidance for material selection for the next-generation SSBs. Solid-state batteries are considered the next generation of batteries, but they still suffer from high interfacial resistance. One strategy to mitigate the problem is to use coating. We performed a computational screening to find promising cathode coating compositions. Polyanionic oxides are highlighted for good overall characteristics, and LiH<inf>2</inf>PO<inf>4</inf>, LiTi<inf>2</inf>(PO<inf>4</inf>)<inf>3</inf>, and LiPO<inf>3</inf> are particularly appealing candidates. Furthermore, factors including oxygen bond covalency and Li content are identified to affect oxidation stability of polyanionic oxide coatings. © 2019

### 总序号 241 / 274｜RE241
- ZoteroKey: 9LLCQIAB
- 相关性等级: B
- 发表年份: 2021
- 作者: Xie, X.-W.; Spotte-Smith, E.W.; Wen, M.; Patel, H.D.; Blau, S.M.; Persson, K.A.
- 标题: Data-driven prediction of formation mechanisms of lithium ethylene monocarbonate with an automated reaction network
- 期刊: Journal of the American Chemical Society
- DOI: 10.1021/jacs.1c05807
- 摘要: Interfacial reactions are notoriously difficult to characterize, and robust prediction of the chemical evolution and associated functionality of the resulting surface film is one of the grand challenges of materials chemistry. The solid-electrolyte interphase (SEI), critical to Li-ion batteries (LIBs), exemplifies such a surface film, and despite decades of work, considerable controversy remains regarding the major components of the SEI as well as their formation mechanisms. Here we use a reaction network to investigate whether lithium ethylene monocarbonate (LEMC) or lithium ethylene dicarbonate (LEDC) is the major organic component of the LIB SEI. Our data-driven, automated methodology is based on a systematic generation of relevant species using a general fragmentation/recombination procedure which provides the basis for a vast thermodynamic reaction landscape, calculated with density functional theory. The shortest pathfinding algorithms are employed to explore the reaction landscape and obtain previously proposed formation mechanisms of LEMC as well as several new reaction pathways and intermediates. For example, we identify two novel LEMC formation mechanisms: one which involves LiH generation and another that involves breaking the (CH2)O-C(O)OLi bond in LEDC. Most importantly, we find that all identified paths, which are also kinetically favorable under the explored conditions, require water as a reactant. This condition severely limits the amount of LEMC that can form, as compared with LEDC, a conclusion that has direct impact on the SEI formation in Li-ion energy storage systems. Finally, the data-driven framework presented here is generally applicable to any electrochemical system and expected to improve our understanding of surface passivation. © 2021 American Chemical Society. All rights reserved.

### 总序号 242 / 274｜RE242
- ZoteroKey: EZ6AFR8U
- 相关性等级: A
- 发表年份: 2025
- 作者: Xie, Y.; Yang, J.; Cao, Y.; Lv, W.; He, Y.-B.; Jiang, L.; Hou, T.
- 标题: InterOptimus: an AI-assisted robust workflow for screening ground-state heterogeneous interface structures in lithium batteries
- 期刊: Journal of Energy Chemistry
- DOI: 10.1016/j.jechem.2025.03.007
- 摘要: The formation of interphase layers, including the cathode-electrolyte interphase (CEI) and solid-electrolyte interphase (SEI), exhibits significant chemical complexity and plays a pivotal role in determining the performance of lithium batteries. Despite considerable advances in simulating the bulk phase properties of battery materials, the understanding of interfaces, including crystalline interfaces that represent the simplest case, remains limited. This is primarily due to challenges in performing ground-state searches for interface microstructures and the high computational costs associated with first-principles methods. Herein, we introduce InterOptimus, an automated workflow designed to efficiently search for ground-state heterogeneous interfaces. InterOptimus incorporates a rigorous, symmetry-aware equivalence analysis for lattice matching and termination scanning. Additionally, it introduces stereographic projection as an intuitive and comprehensive framework for visualizing and classifying interface structures. By integrating universal machine learning interatomic potentials (MLIPs), InterOptimus enables rapid predictions of interface energy and stability, significantly reducing the necessary computational cost in density functional theory (DFT) by over 90%. We benchmarked several MLIPs at three critical lithium battery interfaces, Li<inf>2</inf>S|Ni<inf>3</inf>S<inf>2</inf>, LiF|NCM, and Li<inf>3</inf>PS<inf>4</inf>|Li, and demonstrated that the MLIPs achieve accuracy comparable to DFT in modeling potential energy surfaces and ranking interface stabilities. Thus, InterOptimus facilitates the efficient determination of ground-state heterogeneous interface structures and subsequent studies of structure-property relationships, accelerating the interface engineering of novel battery materials. © 2025 Science Press

### 总序号 243 / 274｜RE243
- ZoteroKey: 532XL8YJ
- 相关性等级: A
- 发表年份: 2025
- 作者: Xiong, Y.; Lin, Z.; Li, J.; Li, Z.; Cheng, A.; Zhang, X.
- 标题: Design of low-resistance composite electrolytes for solid-state batteries based on machine learning
- 期刊: Acta Mechanica Solida Sinica
- DOI: 10.1007/s10338-024-00571-8
- 摘要: Determining the optimal ceramic content of the ceramics-in-polymer composite electrolytes and the appropriate stack pressure can effectively improve the interfacial contact of solid-state batteries (SSBs). Based on the contact mechanics model and constructed by the conjugate gradient method, continuous convolution, and fast Fourier transform, this paper analyzes and compares the interfacial contact responses involving the polymers commonly used in SSBs, which provides the original training data for machine learning. A support vector regression model is established to predict the relationship between the content of ceramics and the interfacial resistance. The Bayesian optimization and K-fold cross-validation are introduced to find the optimal combination of hyperparameters, which accelerates the training process and improves the model’s accuracy. We found the relationship between the content of ceramics, the stack pressure, and the interfacial resistance. The results can be taken as a reference for the design of the low-resistance composite electrolytes for solid-state batteries. © The Chinese Society of Theoretical and Applied Mechanics 2025.

### 总序号 244 / 274｜RE244
- ZoteroKey: VP6TDEKC
- 相关性等级: A
- 发表年份: 2024
- 作者: Xu, J.; Wang, Y.; Fu, X.; Yang, Q.; Lian, J.; Wang, L.; Xiao, R.
- 标题: Discovery of new battery materials based on a big data approach
- 期刊: Energy Storage Science and Technology
- DOI: 10.19799/j.cnki.2095-4239.2024.0565
- 摘要: Solid-state batteries are one of the most promising next-generation energy storage technologies. Designing new battery materials with excellent comprehensive performance is expected to improve the performance of batteries. This article focuses on key scientific issues in solid-state batteries, such as migrated ion transport behavior, complex surface/interface phenomena, and microstructural dynamic evolution. Furthermore, it proposes a high-throughput material screening strategy based on multiprecision transmission. It also discusses the outstanding role of machine learning techniques in accelerating the simulation of complex physical and chemical processes and analyzing the structure-properties relationships of batteries. Benefiting from the application of multiprecision transmission concepts and machine learning techniques, the efficient acquisition of fast ion conductor materials can be achieved from various perspectives, such as direct screening, element substitution, crystal structure construction, and the design of amorphous structures. This allows for a multidimensional analysis of ionic transport performance and microscopic mechanisms, greatly enriching the range of candidate materials for electrode and solid-state electrolyte materials. In addition, the cloud toolkit designed for the development process of battery materials provides multiple features, such as data archiving, analysis, and reutilization, aimed at automating the material development process. The research paradigm and models based on big data introduced in this article, together with emerging machine learning technologies, can effectively accelerate the design and development process of new battery materials, deepen the understanding of complex physical and chemical phenomena inside batteries, and promote the design of practical new solid-state battery materials. © 2024 Editorial office of Energy Storage Science and Technology. All rights reserved.

### 总序号 245 / 274｜RE245
- ZoteroKey: TFMPLXGP
- 相关性等级: B
- 发表年份: 2015
- 作者: Yada, C.; Lee, C.E.; Laughman, D.; Hannah, L.; Iba, H.; Hayden, B.E.
- 标题: A high-throughput approach developing lithium-niobium-tantalum oxides as electrolyte/cathode interlayers for high-voltage all-solid-state lithium batteries
- 期刊: Journal of the Electrochemical Society
- DOI: 10.1149/2.0661504jes
- 摘要: The ever-increasing interest in sustainable mobility is driving the development of innovative batteries with increased energy densities relative to currently commercialized lithium-ion batteries. All-solid-state batteries using 5 V-class positive electrodes are one of those batteries due to their larger volumetric energy density and their superior durability. However, their power density tends to be limited by the large charge transfer resistance at their electrolyte/5 V-electrode interfaces; one explanation for this is the development of significant Li+ deficient layers at the interface. Here we propose a new interlayer material that would effectively resolve the Li+ deficient layers. The partially-crystallized Li<inf>56</inf>Nb<inf>22</inf>Ta<inf>22</inf> oxide was identified using the molecular beam epitaxy (MBE) based high-throughput physical vapor deposition (HT-PVD) approach. Its higher ionic conductivity of 4.2 μS cm-1 and higher permittivity of 165 when measured at 254 kHz, relative to those of conventional LiNbO<inf>3</inf> interlayer (1.8 μS cm-1 and 95, respectively) will be effective for fast charge transfer reactions at the electrolyte/cathode interfaces in 5 V-class all-solid-state batteries. © The Author(s) 2015.

### 总序号 246 / 274｜RE246
- ZoteroKey: SQN2LPVK
- 相关性等级: C
- 发表年份: 2025
- 作者: Yang, B.; Chen, N.; Tian, J.; Sun, L.; Deng, C.; Shang, Y.; Liu, Z.; Wu, N.; Zhao, L.; Wu, F.; Xia, D.; Chen, R.
- 标题: Hopping-phase ion bridge enables fast Li+ transport in functional garnet-type solid-state battery at room temperature
- 期刊: Advanced Materials
- DOI: 10.1002/adma.202415966
- 摘要: Composite polymer electrolytes (CPEs) containing Li<inf>6.4</inf>La<inf>3</inf>Zr<inf>1.4</inf>Ta<inf>0.6</inf>O<inf>12</inf> (LLZTO) is widely regarded as leading candidate for high energy density solid-state lithium-metal batteries due to its exceptional ionic conductivity and environmental stability. However, Li<inf>2</inf>CO<inf>3</inf> and LiOH layers at LLZTO surface greatly hinder Li+ transport between LLZTO-polymer and the electrode–electrolyte interface. Herein, the surface of LLZTO is boronized to obtain functionalized LLZTO, and its conversion mechanism is clarified. By dissolving the crystal structure of cellulose to obtain hopping-phase ion bridge (HPIB), which release the Li+ transport activity of its oxygen-containing polar functional group (─OH, ─O─). Therefore, a high-throughput ion transporter (HTIT-37) with high ion transfer number (0.86) is prepared by introducing the HPIB into functionalized LLZTO and polyvinylidene fluoride interface by intermolecular hydrogen bond interaction, and it is demonstrated that the HPIB acts as a “highway” for the Li+ across this heterogeneous interface. Moreover, the HPIB is found to self-adsorb on the SEI surface, leading to fast Li+ transport kinetics at anode–CPE interface. Thus, the lifespan of Li|HTIT-37|Li is over 8000 h, and the critical current density exceeds 2.3 mA cm−2. The LiNi<inf>0.5</inf>Co<inf>0.2</inf>Mn<inf>0.3</inf>O<inf>2</inf>|Li and Li<inf>1.2</inf>Ni<inf>0.13</inf>Co<inf>0.13</inf>Mn<inf>0.54</inf>O<inf>2</inf>|Li battery remains stable with the HPIB-enhanced electrode process, proving the application potential of LLZTO-based CPE in high energy density SSLMB. © 2025 Wiley-VCH GmbH.

### 总序号 247 / 274｜RE247
- ZoteroKey: X5KQIXZL
- 相关性等级: A
- 发表年份: 2025
- 作者: Yang, D.; Xu, P.; Xu, C.; Zhou, Q.; Liao, N.
- 标题: Highly stable silicon oxycarbide all-solid-state batteries enabled by machined learning accelerated screening of oxides and sulfides electrolytes
- 期刊: Journal of Colloid and Interface Science
- DOI: 10.1016/j.jcis.2024.07.200
- 摘要: Traditional trial–error approach severely limits and restricts rapid development of high-performance anode and electrolytes materials, searching huge parameters space of various anode-solid electrolyte interfaces in an effective and efficient way is the key issue. Here, a novel computational strategy combining machine learning and first-principles is proposed to achieve efficient high-throughput screening of oxides and sulfides electrolytes for highly stable silicon oxycarbide all-solid-state batteries. First-principles calculations demonstrate significant compact of material type and elemental doping on interfacial compatibility between silicon oxycarbide and various electrolytes. By proposing several novel descriptors including interfacial adhesion and formation energies of frozen system with low computation cost, the amounts of demanded trainings data are significantly reduced. Gradient-boosted regression tree model shows low mean absolute errors of 0.09 and high R2 value of 0.99 for the prediction of interface formation energy, demonstrating ultrahigh accuracy and reliability of the algorithm. The present work discovers a series of uninvestigated stable anode-solid electrolytes interfacial couples for further experimental preparation. © 2024 Elsevier Inc.

### 总序号 248 / 274｜RE248
- ZoteroKey: UJFZXWCE
- 相关性等级: A
- 发表年份: 2021
- 作者: Yang, G.; Lehmann, M.L.; Zhao, S.; Li, B.; Ge, S.; Cao, P.-F.; Delnick, F.M.; Sokolov, A.P.; Saito, T.; Nanda, J.
- 标题: Anomalously high elastic modulus of a poly(ethylene oxide)-based composite electrolyte
- 期刊: Energy Storage Materials
- DOI: 10.1016/j.ensm.2020.11.031
- 摘要: The practical use of lithium metal anodes in solid-state batteries requires a polymer membrane with high lithium-ion conductivity, thermal/electrochemical stability, and mechanical strength. The primary challenge is to effectively decouple the ionic conductivity and mechanical strength of the polymer electrolytes. We report a remarkably facile single step synthetic strategy based on in-situ crosslinking of poly(ethylene oxide) (xPEO) in the presence of a woven glass fiber (GF). Such a simple method yields composite polymer electrolytes (CPE) of anomalously high elastic modulus up to 2.5 GPa over a broad temperature range (20 °C – 245 °C) that has never been previously documented. An unsupervised machine learning algorithm, K-mean clustering analysis, was implemented on the hyperspectral Raman mapping at the xPEO/GF interface. Using such a unique means, we show for the first time that the promoted mechanical strength originates from xPEO and GF interactions through dynamic hydrogen and ionic bonding. High ionic conductivity is achieved by the addition plasticizer (e.g. tetraglyme), where trifluoromethanesulfonate anions are tethered to the xPEO matrix and Li+ cations are favorably transported through coordination with the plasticizer. Further, stringent galvanostatic cycling tests indicates the CPE can be stably cycled for >3000 h in a Li-metal symmetric cell at a moderate temperature (nearly 1500 Coulombs/cm2 Li equivalents), outperforming most of the PEO-based electrolytes. The GF reinforced CPE reported here has multifunctional uses, such as solid electrolytes for all solid-state batteries and membranes for redox-flow batteries. Although the focus of this study is on lithium-based batteries, the results are equally promising for other alkali metal based batteries such as sodium and potassium. © 2020

### 总序号 249 / 274｜RE249
- ZoteroKey: 5HXVLMZF
- 相关性等级: C
- 发表年份: 2025
- 作者: Yang, Z.; Pan, J.; Wu, H.; Shi, K.; Chen, Z.; Li, J.; Huang, W.; Yang, T.; Hong, Y.; Zhang, R.; Lu, Z.; Li, J.; Liu, Q.
- 标题: Construction of high-throughput interface phase using boron containing anions to regulate solvation structure and achieve high-performance sodium metal batteries
- 期刊: Nano Energy
- DOI: 10.1016/j.nanoen.2025.111083
- 摘要: The commercialization of sodium metal batteries (SMBs) remains challenging due to the instability of the solid electrolyte interphase (SEI) and cathode electrolyte interphase (CEI), resulting in rapid capacity degradation under harsh cycling conditions. In this paper, a novel electrolyte additive, sodium difluoro-oxalate borate (NaDFOB), was developed to address these challenges. NaDFOB effectively improved the stability of the SEI/CEI by forming a solid electrolyte interphase enriched in NaF and B<inf>2</inf>O<inf>3</inf>. This modification was shown to significantly inhibit cathodic transition metal leaching and anodic sodium dendrite growth. The capacity retention of Hard Carbon (HC) || NaNi<inf>0.33</inf>Fe<inf>0.33</inf>Mn<inf>0.33</inf>O<inf>2</inf> (NFM) cylindrical battery containing BE-NaDFOB electrolyte was94.1 % after 1000 cycles of charging and discharging at 0.5 C. The electrolyte with BE-NaDFOB electrolyte is capable of stable operation at –40 °C∼60 °C in Na || NFM batteries. This work explained the effect of the introduction of the additive NaDFOB on the solvation structure of the bulk electrolyte, the decomposition mechanism of NaDFOB that formed a uniform solid electrolyte interface film (CEI/SEI) on the surface of the anode and cathode, and the rapid desolvation of sodium ions. The rapid desolvation of sodium ions contributed to the formation of a high-flux SEI (Refers to the movement and distribution of sodium ions at the solid-state incremental electrolyte (SEI) during deposition or stripping). © 2025 Elsevier Ltd

### 总序号 250 / 274｜RE250
- ZoteroKey: EYAHSZCF
- 相关性等级: D
- 发表年份: 2026
- 作者: Ye, W.; Chen, X.; Hao, X.; Xie, Y.; Gong, F.; He, L.; Han, X.; Wang, H.; Ouyang, M.
- 标题: MELODI: an explainable machine learning method for mechanistic disentanglement of battery calendar aging
- 期刊: Journal of Energy Chemistry
- DOI: 10.1016/j.jechem.2025.09.006
- 摘要: Lithium-ion batteries (LIBs) are widely deployed, from grid-scale storage to electric vehicles. LIBs remain stationary most of their service life, where calendar aging degrades capacity. Understanding the mechanisms of LIB calendar aging is crucial for extending battery lifespan. However, LIB calendar aging is influenced by multiple factors, including battery material, its state, and storage environment. Calendar aging experiments are also time-consuming, costly, and lack standardized testing conditions. This study employs a data-driven approach to establish a cross-scale database linking materials, side-reaction mechanisms, and calendar aging of LIBs. MELODI (Mechanism-informed, Explainable, Learning-based Optimization for Degradation Identification) is proposed to identify calendar aging mechanisms and quantify the effects of multi-scale factors. Results reveal that cathode material loss drives up to 91.42 % of calendar aging degradation in high-nickel (Ni) batteries, while solid electrolyte interphase growth dominates in lithium iron phosphate (LFP) and low-Ni batteries, contributing up to 82.43 % of degradation in LFP batteries and 99.10 % of decay in low-Ni batteries, respectively. This study systematically quantifies calendar aging in commercial LIBs under varying materials, states of charge, and temperatures. These findings offer quantitative guidance for experimental design or battery use, and implications for emerging applications like aerial robotics, vehicle-to-grid, and embodied intelligence systems. © 2025 Science Press

### 总序号 251 / 274｜RE251
- ZoteroKey: PUG6ZZJ7
- 相关性等级: C
- 发表年份: 2023
- 作者: Yi, X.; Guo, Y.; Chi, S.; Pan, S.; Geng, C.; Li, M.; Li, Z.; Lv, W.; Wu, S.; Yang, Q.-H.
- 标题: Surface Li2CO3 mediated phosphorization enables compatible interfaces of composite polymer electrolyte for solid-state lithium batteries
- 期刊: Advanced Functional Materials
- DOI: 10.1002/adfm.202303574
- 摘要: Composite polymer electrolytes (CPEs) are subject to interface incompatibilities due to the space charge layer of ceramic and polymer phases. The intensive dehydrofluorination of poly(vinylidene fluoride-co-hexafluoropropylene) (PVDF-HFP) incorporating Li<inf>7</inf>La<inf>3</inf>Zr<inf>2</inf>O<inf>12</inf> (LLZO) significantly compromises electro-chemo-mechanical properties and compatibilities with electrodes. Herein, this study addresses the challenges by precisely phosphatizing LLZO surfaces through a surface Li<inf>2</inf>CO<inf>3</inf> mediated chemical reaction. The designed neutral chemical environment of LLZO surfaces ensures high air stability and effective suppression of PVDF-HFP dehydrofluorination. This greatly facilitates the uniform distribution of ceramic and polymer phases, and fast interfacial Li+ exchange, establishing high-throughput ion percolation pathways and distinctly enhancing ionic conductivity and transference number. Moreover, the dramatically reduced formation of dehydrofluorination products and an in situ formed interphase layer between phosphatized surface and a Li metal anode stabilize the Li/CPE and cathode/CPE interfaces, which provide a symmetric Li/Li cell and solid-state Li/LiFePO<inf>4</inf> and Li/LiNi<inf>0.8</inf>Co<inf>0.1</inf>Mn<inf>0.1</inf>O<inf>2</inf> cells an exceptional cycling performance at room temperature. This study emphasizes the vital importance of achieving electro-chemo-mechanical compatibilities for CPEs and provides a new waste to wealth route. © 2023 Wiley-VCH GmbH.

### 总序号 252 / 274｜RE252
- ZoteroKey: XU9IYQCM
- 相关性等级: B
- 发表年份: 2024
- 作者: Yoon, S.; Kee, J.; Kim, J.; Min, W.; Kim, D.
- 标题: Data-driven unlocking volume conservation in single-crystal Ni-rich layered oxides
- 期刊: Energy Storage Materials
- DOI: 10.1016/j.ensm.2024.103346
- 摘要: Our study redefines anisotropic lattice variation through volume conservation (VC) in single-crystal (SC) Ni-rich layered oxides to facilitate long-term cycling stability. Data-driven analysis of the correlation heatmap of the five covariate variables and cycling retention enables precise cut-off voltage modulation for high-energy-density Ni-rich cathodes. We establish the anisotropic variation between a and c lattice constants as critical, leading to interfacial microcracks formation in degrading cycling retention. A balanced use of this variation, verified through computational models, Li<inf>1−</inf><inf>x</inf>[Ni<inf>10/12</inf>Co<inf>1/12</inf>Mn<inf>1/12</inf>]O<inf>2</inf> (NCM) and Li<inf>1−</inf><inf>x</inf>[Ni<inf>10/12</inf>Co<inf>1/12</inf>Ti<inf>1/12</inf>]O<inf>2</inf> (NCT), creates a volumetric stress free state at the inflection point. Unfortunately, two-scale challenges, namely macroscopic and local structure lattice misfits, which trigger intragranular microcracks, remain unresolved. Formation energy diagrams show biphasic reaction causing macroscopic lattice misfit based on the lattice direction occurring below x = 0.75 in both cathode models. Its effect can be mitigated by doping Ti into the Ni-rich material. Atomistic misfits of in-plane and out-of-plane directions are observed. Furthermore, MO<inf>2</inf> and LiO<inf>2</inf> slabs anisotropically vary in the complexes for NCM and NCT. Moreover, Ti-doped layered oxide clearly reduces local structural misfits and anisotropy. The proposed VC holds potential as a universal parameter for durable Ni-rich layered oxide fabrication for lithium-ion batteries. © 2024 Elsevier B.V.

### 总序号 253 / 274｜RE253
- ZoteroKey: G6EUK8GR
- 相关性等级: D
- 发表年份: 2021
- 作者: Yoon, Y.; Kim, M.J.; Kim, J.J.
- 标题: Machine learning to electrochemistry: analysis of polymers and halide ions in a copper electrolyte
- 期刊: Electrochimica Acta
- DOI: 10.1016/j.electacta.2021.139424
- 摘要: This study introduces the role of machine learning in improving the electrochemical analyses for the simultaneous quantifications of multiple chemicals. Here, Cu electrolyte containing Cl− and polyethylene glycol as additives was employed as a model analyte. These additives, which are redox-inactive when adsorbed onto the surface of an electrode, significantly affect Cu redox reactions. Conventional analyses cannot reveal the detailed dynamic changes in these additives owing to inherently weak signals and interference between the adsorbates. Thus, this study demonstrates how a combination of electrochemical analyses and neural network-based machine learning can identify and quantify four different additives from a single voltammogram, overcoming the present limitations. Further, instead of simply increasing the amount of data for training, chemical treatment is applied based on an understanding of Cu–adsorbate interactions to improve the performance of machine learning-based analyses. The developed method can also advance the simultaneous electrochemical analyses of other multicomponent systems. © 2021

### 总序号 254 / 274｜RE254
- ZoteroKey: FXMQCPVP
- 相关性等级: A
- 发表年份: 2025
- 作者: You, Y.; Zhang, D.; Wu, Z.; Lü, T.-Y.; Cao, X.; Sun, Y.; Zhu, Z.-Z.; Wu, S.
- 标题: Grain boundary amorphization as a strategy to mitigate lithium dendrite growth in solid-state batteries
- 期刊: Nature Communications
- DOI: 10.1038/s41467-025-59895-9
- 摘要: Solid-state lithium metal batteries using garnet-type Li<inf>7</inf>La<inf>3</inf>Zr<inf>2</inf>O<inf>12</inf> electrolytes hold immense promise for next-generation energy storage, but grain boundary defects promote lithium redistribution and dendrite formation, compromising performance and safety. To address this, we investigate lithium behavior at these boundaries using machine learning potentials and molecular dynamics simulations. Energy minimization drives lithium accumulation or depletion at grain boundaries depending on cavity fraction and local lithium concentration. Crack-like boundary voids facilitate lithium protrusions and dendrites at the electrolyte/negative electrode interface, increasing short-circuit risks. Controlled grain boundary melting achieves selective amorphization while preserving bulk crystallinity. This structural modification slightly reduces ionic conductivity but enhances interfacial electronic and mechanical properties, suppressing lithium aggregation and alleviating interfacial protrusions. In this work, we demonstrate how grain boundary structures govern lithium redistribution dynamics and dendrite formation mechanisms. We further propose targeted grain boundary amorphization as an effective strategy to engineer robust solid-state electrolyte microstructures that improve battery cyclability and safety. © The Author(s) 2025.

### 总序号 255 / 274｜RE255
- ZoteroKey: Z88PPZNR
- 相关性等级: B
- 发表年份: 2019
- 作者: Yu, S.; Park, H.; Siegel, D.J.
- 标题: Thermodynamic assessment of coating materials for solid-state Li, Na, and K batteries
- 期刊: ACS Applied Materials & Interfaces
- DOI: 10.1021/acsami.9b11001
- 摘要: The development of all-solid-state batteries (ASSBs) presents a pathway to enhance the energy density and safety of conventional Li-ion batteries that use liquid electrolytes. However, one of the more promising categories of solid electrolytes (SEs), sulfides, are generally unstable in contact with common electrode materials, resulting in SE decomposition and high interfacial resistance. Recent studies have indicated that the application of coatings can, in some cases, stabilize the electrode/SE interface, reducing the likelihood for harmful interfacial reactions. Here, stable coatings for Li, Na, and K ASSBs are identified. In total, the stability windows for 1112 ternary alkali-metal-based compounds were assessed, including fluorides, chlorides, oxides, sulfides, phosphides, and nitrides. In general, the fluorides and chlorides exhibit the highest oxidative stability, suggesting that they are good choices for stabilizing SE/cathode interfaces. In contrast, sulfides, phosphides, and nitrides exhibit much lower oxidative stabilities, with many of these materials predicted to decompose above 2 V. At the anode/SE interface, nitrides and oxides are predicted to be the most effective coatings, as they are generally the most stable against reductive decomposition. As expected, sulfides and phosphides are the least stable class of materials under reducing conditions. Overall, oxides appear to be the most versatile class of coating materials: several oxides are predicted to exhibit stability windows ranging from 0 to 3 V with respect to Li/Li+, Na/Na+, or K/K+. Examples of promising oxides for stabilizing the SE/anode interface include Li<inf>5</inf>AlO<inf>4</inf>, Li<inf>4</inf>SiO<inf>4</inf>, NaAlO<inf>2</inf>, Na<inf>3</inf>PO<inf>4</inf>, KAlO<inf>2</inf>, and K<inf>3</inf>PO<inf>4</inf>. Similarly, promising compounds for stabilizing the SE/cathode interface include NaPO<inf>3</inf> and KPO<inf>3</inf>. Finally, the possibility for kinetic stabilization suggests that additional ternary oxides (e.g., based on Ga, Nb, Sb, and Ta) may be viable coatings at the SE/cathode interface. © 2019 American Chemical Society.

### 总序号 256 / 274｜RE256
- ZoteroKey: U9ECQIT4
- 相关性等级: B
- 发表年份: 2024
- 作者: Zhang, C.; Calegari Andrade, M.F.; Goldsmith, Z.K.; Raman, A.S.; Li, Y.; Piaggi, P.M.; Wu, X.; Car, R.; Selloni, A.
- 标题: Molecular-scale insights into the electrical double layer at oxide-electrolyte interfaces
- 期刊: Nature Communications
- DOI: 10.1038/s41467-024-54631-1
- 摘要: The electrical double layer (EDL) at metal oxide-electrolyte interfaces critically affects fundamental processes in water splitting, batteries, and corrosion. However, limitations in the microscopic-level understanding of the EDL have been a major bottleneck in controlling these interfacial processes. Herein, we use ab initio-based machine learning potential simulations incorporating long-range electrostatics to unravel the molecular-scale picture of the EDL at the prototypical anatase TiO<inf>2</inf>-electrolyte interface under various pH conditions. Our large-scale simulations, capable of capturing interfacial water dissociation/recombination reactions and electrolytic proton transport, provide unprecedented insights into the detailed structure of the EDL. Moreover, the larger capacitance of the EDL under basic relative to acidic conditions, originating from the higher affinity of the cations for the oxide surface, is found to give rise to distinct charging mechanisms on negative and positive surfaces. Our results are validated by the agreement between the computed EDL capacitance and experimental data. © The Author(s) 2024.

### 总序号 257 / 274｜RE257
- ZoteroKey: HWUPQTHV
- 相关性等级: C
- 发表年份: 2025
- 作者: Zhang, C.; Yu, Z.; Car, R.; Selloni, A.
- 标题: Tuning water dissociation at oxide–electrolyte interfaces with electric fields
- 期刊: Proceedings of the National Academy of Sciences of the United States of America
- DOI: 10.1073/pnas.2505929122
- 摘要: Understanding how electric fields influence water dissociation at heterogeneous interfaces is crucial for controlling interfacial chemical reactions and advancing next-generation energy technologies. Herein, ab initio–based machine learning simulations show that even small electric field changes can significantly alter the water dissociation fraction at planar TiO<inf>2</inf>–electrolyte interfaces. The resulting free energy difference between undissociated and dissociated interfacial water exhibits a linear dependence on the field change with a slope of 1.97 eÅ, which far exceeds the dissociation-induced dipole change of a water molecule. Employing a machine-learned collective variable to investigate the reaction statistics of thousands of water dissociation/recombination events, we find that small electric field changes exert minor effects on individual reaction energy barriers but significantly influence the populations of local configurations associated with initial states that are most favorable for reactions. These findings elucidate the pronounced impact of electric fields on interfacial water dissociation and reveal a mechanism for electric-field-controlled chemical reactions. © © 2025 the Author(s). Published by PNAS.

### 总序号 258 / 274｜RE258
- ZoteroKey: T66PTVBH
- 相关性等级: A
- 发表年份: 2024
- 作者: Zhang, D.; You, Y.; Wu, F.; Cao, X.; Lü, T.-Y.; Sun, Y.; Zhu, Z.-Z.; Wu, S.
- 标题: Exploring the relationship between composition and Li-ion conductivity in the amorphous Li-La-Zr-O system
- 期刊: ACS Materials Letters
- DOI: 10.1021/acsmaterialslett.3c01558
- 摘要: Amorphous Li-La-Zr-O (a-LLZO), a promising candidate for solid electrolytes in all-solid-state Li batteries, demonstrates exceptional dendrite-inhibiting properties. By adjustment of its elemental composition, the Li-ion conductivity of a-LLZO can be modulated. In this study, we developed an interatomic potential function based on machine learning to describe amorphous LLZO systems with varying compositions. The relationship between element ratios and Li-ion conductivity is investigated by utilizing molecular dynamics simulations covering a wide range of spatial and temporal scales. Our results indicate that the degree of aggregation between La-La atoms is more severe than that between Zr-Zr atoms. Maintaining a constant Li content while increasing the level of Zr and reducing the level of La in the amorphous structure can create additional vacancies and promote Li ion diffusion. © 2024 American Chemical Society.

### 总序号 259 / 274｜RE259
- ZoteroKey: EHCJQGK4
- 相关性等级: B
- 发表年份: 2020
- 作者: Zhang, L.; He, B.; Zhao, Q.; Zou, Z.; Chi, S.; Mi, P.; Ye, A.; Li, Y.; Wang, D.; Avdeev, M.; Adams, S.; Shi, S.
- 标题: A database of ionic transport characteristics for over 29 000 inorganic compounds
- 期刊: Advanced Functional Materials
- DOI: 10.1002/adfm.202003087
- 摘要: Transport characteristics of ionic conductors play a key role in the performance of electrochemical devices such as solid-state batteries, solid-oxide fuel cells, and sensors. Despite the significance of the transport characteristics, they have been experimentally measured only for a very small fraction of all inorganic compounds, which limits the technological progress. To address this deficiency, a database containing crystal structure information, ion migration channel connectivity information, and 3D channel maps for over 29 000 inorganic compounds is presented. The database currently contains ionic transport characteristics for all potential cation and anion conductors, including Li+, Na+, K+, Ag+, Cu(2)+, Mg2+, Zn2+, Ca2+, Al3+, F−, and O2−, and this number is growing steadily. The methods used to characterize materials in the database are a combination of structure geometric analysis based on Voronoi decomposition and bond valence site energy (BVSE) calculations, which yield interstitial sites, transport channels, and BVSE activation energy. The computational details are illustrated on several typical compounds. This database is created to accelerate the screening of fast ionic conductors and to accumulate descriptors for machine learning, providing a foundation for large-scale research on ion migration in inorganic materials. © 2020 WILEY-VCH Verlag GmbH & Co. KGaA, Weinheim

### 总序号 260 / 274｜RE260
- ZoteroKey: 6EX5MYHH
- 相关性等级: D
- 发表年份: 2026
- 作者: Zhang, W.; Wang, Y.; Li, W.; Li, Y.; Sun, L.; Zhang, X.
- 标题: Recent progress on multi-scale calculation of perovskite-based proton-conducting electrolytes for proton ceramic fuel cells
- 期刊: Applied Energy
- DOI: 10.1016/j.apenergy.2025.127019
- 摘要: Proton ceramic fuel cells have received much attention as efficient energy conversion technologies due to their relatively mild operating temperature, low cost and excellent performance. Perovskite-type oxides are the core electrolyte materials that affect the efficiency of proton ceramic fuel cells due to the inherent property of allowing proton traversal. In this paper, we provide a systematic review of multi-scale simulations, which can reveal proton absorption and conduction mechanisms from the atomic scale to the macroscopic scale to screen novel electrolyte materials and reveal their constitutive relationships. To accelerate proton conduction, atomic-scale simulations based on first-principles calculations of density-functional theory have provided an important theoretical tool for revealing the proton transport mechanism of perovskite-based proton conductors and optimizing the material design in recent years. The integration of density-functional theory with conventional experiments, molecular dynamics, and machine learning is emphasized, which will accelerate the development process of high-performance electrolytes for proton ceramic fuel cells. Firstly, a major overview of the application of first-principles and molecular dynamics calculations to the study of perovskite-based proton-conducting electrolytes is presented, including the electronic structure and its phase stability, thermodynamic and chemical properties, and the kinetic properties and mechanisms of proton absorption and conduction. The integrated pairing of multi-scale optimization of perovskite-based proton-conducting electrolytes and the use of machine learning and high-throughput screening to optimize the important decisions of candidate materials are also discussed. Some representative examples are given in turn. In particular, the focus is summarized on defect regulation mechanisms, proton migration path resolution, the process of protons crossing grain boundaries, and the prediction of novel materials. The auxiliary relationship between theoretical calculations and experimental characterization is also explored. Finally, from a personal perspective, the current challenges and future directions of computationally driven proton conductor electrolyte materials with multi-scale interconvergence are discussed. © 2025 Elsevier Ltd

### 总序号 261 / 274｜RE261
- ZoteroKey: LLCYGB28
- 相关性等级: A
- 发表年份: 2023
- 作者: Zhang, X.; Luo, C.; Menga, N.; Zhang, H.; Li, Y.; Zhu, S.-P.
- 标题: Pressure and polymer selections for solid-state batteries investigated with high-throughput simulations
- 期刊: Cell Reports Physical Science
- DOI: 10.1016/j.xcrp.2023.101328
- 摘要: Polymer coatings and high mechanical pressure are promising solutions for improving interfacial contact in all-solid-state lithium metal batteries. However, design guidelines for polymer type, thickness, and stack pressure are still missing. In this study, we present a model for mechanics at the interface of polymer-coated solid-state electrolytes in contact with a lithium metal anode, considering lithium creep, polymer viscoelasticity, and pressure-driven electrochemistry. We cover various common polymer coatings, eventually highlighting the dependence of interfacial resistance on stack pressure and coating thickness. A machine learning algorithm with high-throughput calculations is used to optimize the combination of pressure and coating thicknesses. Numerical results are in good agreement with existing experimental evidence. A transition map is derived, which may serve as design guideline in predicting the values of current density, stack pressure, and polymeric thickness able to ensure a steady performance over time. © 2023 The Author(s)

### 总序号 262 / 274｜RE262
- ZoteroKey: 9XQXSP4Z
- 相关性等级: C
- 发表年份: 2022
- 作者: Zhang, Y.; Xie, X.-W.; Wang, X.-H.; Gu, H.; Xing, J.-J.; Guo, B.-K.; Guo, X.-X.
- 标题: High-throughput dynamic modeling of Li migration behaviors in garnet electrolyte
- 期刊: Acta Materialia
- DOI: 10.1016/j.actamat.2021.117476
- 摘要: Showering electrons into Li<inf>6.4</inf>La<inf>3</inf>Zr<inf>1.4</inf>Ta<inf>0.6</inf>O<inf>12</inf> (LLZTO) can create a finite surface charging layer to drive the expulsion of metal lithium out the garnet electrolyte, thanks to high ionic conductivity, low electron conductivity and good thermochemical stability of the ceramic electrolyte. Tantalum distribution within the microstructure may control the lithium migration behaviors, which affects lithium dendrite formation through all-solid-state lithium-ion batteries. In this study, we employ a high-throughput lithium expulsion experiment in a scanning electron microscope to model the Li+ migration behaviors within the garnet microstructure. Ta-rich and Ta-poor zones were found to co-exist within the matrix of LLZTO grains, which was densified by a two-step reactive sintering. By associating the modeling parameters of the parallel lithium expulsion events with their local ionic conductivity, three types of lithium migration processes were categorized and their correlations with the inhomogeneous garnet phase could be revealed. Such dynamic modeling reveals not only the origin of variable conductivity, but also those intra-granular boundaries as easier migration paths and accumulation sites for Li+ than the grain boundaries. Charging and subsequent expulsion turn the garnet surface as an anode in a half-battery, even when the driving electric field varies with the changing conductivity of lithium in the electrolyte. © 2021 Acta Materialia Inc.

### 总序号 263 / 274｜RE263
- ZoteroKey: 95XAQ8KH
- 相关性等级: D
- 发表年份: 2024
- 作者: Zhang, Y.-C.; Hou, M.; Liu, H.-X.; Cao, H.; Deng, L.; Zhu, Y.-F.; Li, Y.-J.; Wang, Z.-B.; Xiao, Y.
- 标题: Phase evolutions of sodium layered oxide cathodes during thermal fluctuations
- 期刊: Chemical Communications
- DOI: 10.1039/d4cc05901h
- 摘要: Layered transition metal oxide (Na<inf>x</inf>TMO<inf>2</inf>) cathodes are considered highly appropriate for the practical applications of sodium-ion batteries (SIBs) owing to their facile synthesis and high theoretical capacity. Generally, the phase evolution behaviors of Na<inf>x</inf>TMO<inf>2</inf> during solid-state reactions at high temperature closely related to their carbon footprint, prime cost, and the eventual electrochemical properties, while the thermal stability in various desodiated states associated with wide temperature fluctuations are extremely prominent to the electrochemical properties and safety of SIB devices. Therefore, in this review, the influences of sintering conditions such as pyrolysis temperature, soaking time, and cooling rates on the phase formation patterns of Na<inf>x</inf>TMO<inf>2</inf> are summarized. The competition between thermodynamics and kinetics during phase growth is extensively discussed. An overview on thermal stability enhancement strategies, such as elemental composition modulations, surface reconstructions, and polyphase symbiosis reported in previous works is provided. Furthermore, phase transition behaviors together with alterations in battery system temperatures under various electro-/chemical environments are discussed. Finally, we prospect the highly efficient preparations and high-heat-resistance designs of Na<inf>x</inf>TMO<inf>2</inf> layered oxides. © The Royal Society of Chemistry 2025.

### 总序号 264 / 274｜RE264
- ZoteroKey: CZSRL94C
- 相关性等级: B
- 发表年份: 2025
- 作者: Zhang, Z.; Lee, J.K.J.; Li, Y.; Zhou, W.; Wu, G.-H.; Lyu, H.; Wan, J.; Chen, H.; Huang, W.; Ye, Y.; Cui, Y.; Schmid, M.F.; Chiu, W.
- 标题: Resolving three-dimensional nanoscale heterogeneities in lithium metal batteries with cryoelectron tomography
- 期刊: Matter
- DOI: 10.1016/j.matt.2025.102266
- 摘要: Current direct observation of sensitive battery materials and interfaces primarily relies on two-dimensional (2D) imaging, leaving out their three-dimensional (3D) relationship. Here, we used cryoelectron tomography (cryo-ET) to visualize the lithium metal anode in 3D at nanometer resolution and cryoelectron microscopy (cryo-EM) to reveal atomic details in local regions. We imaged both freshly prepared and calendar-aged Li metal anodes to reveal the development of LiH in Li dendrites and the Li-LiH interface, as well as the development of the solid-electrolyte interphase (SEI). Using a convolutional neural network-based technique, the 3D arrangement of Li metal, along with nanoscale LiH and Cu heterogeneities in dendrites, was visualized and annotated. In longer-term calendar aging, we observed more substantial LiH growth accompanied by extended SEI growth. Our results show that the growth of LiH and the extended SEI during battery calendar aging are temporally and spatially separate processes. © 2025 Elsevier Inc.

### 总序号 265 / 274｜RE265
- ZoteroKey: 73SDYEZ4
- 相关性等级: B
- 发表年份: 2020
- 作者: Zhao, Y.; Otto, S.-K.; Brandt, N.; Selzer, M.; Nestler, B.
- 标题: Application of random forests in TOF-SIMS data
- 期刊: 
- DOI: 10.1016/j.procs.2020.08.042
- 摘要: Surface analysis techniques are particularly important in the field of materials science, which help researchers to understand the mechanism behind complex chemical reactions and study the properties of different materials. Time-of-flight secondary ion mass spectrometry (ToF-SIMS), a highly sensitive surface analysis technique, allows the reliable determination of various materials. ToF-SIMS spectra of materials are usually enormously complex since typical raw data may include many peaks over large mass-to-charge ratio (m/z) ranges. Hence, the use of data-mining methods in processing ToF-SIMS data is becoming more popular and important. In this study we show that random forests model can be used to automatically classify several different lithium-containing materials and to extract representative peaks from ToF-SIMS spectra of these materials. Our study shows good performance in analyzing spectra of materials with similar and dissimilar compositions, which can provide researchers with the possibility of quick and automatic analysis of ToF-SIMS data. © 2020 The Authors. Published by Elsevier B.V.

### 总序号 266 / 274｜RE266
- ZoteroKey: KH3G69MI
- 相关性等级: A
- 发表年份: 2023
- 作者: Zhao, Y.; Otto, S.-K.; Lombardo, T.; Henss, A.; Koeppe, A.; Selzer, M.; Janek, J.; Nestler, B.
- 标题: Identification of lithium compounds on surfaces of lithium metal anode with machine-learning-assisted analysis of ToF-SIMS spectra
- 期刊: ACS Applied Materials & Interfaces
- DOI: 10.1021/acsami.3c09643
- 摘要: Detailed knowledge about contamination and passivation compounds on the surface of lithium metal anodes (LMAs) is essential to enable their use in all-solid-state batteries (ASSBs). Time-of-flight secondary ion mass spectrometry (ToF-SIMS), a highly surface-sensitive technique, can be used to reliably characterize the surface status of LMAs. However, as ToF-SIMS data are usually highly complex, manual data analysis can be difficult and time-consuming. In this study, machine learning techniques, especially logistic regression (LR), are used to identify the characteristic secondary ions of 5 different pure lithium compounds. Furthermore, these models are applied to the mixture and LMA samples to enable identification of their compositions based on the measured ToF-SIMS spectra. This machine-learning-based analysis approach shows good performance in identifying characteristic ions of the analyzed compounds that fit well with their chemical nature. Moreover, satisfying accuracy in identifying the compositions of unseen new samples is achieved. In addition, the scope and limitations of such a strategy in practical applications are discussed. This work presents a robust analytical method that can assist researchers in simplifying the analysis of the studied lithium compound samples, offering the potential for broader applications in other material systems. © 2023 The Authors. Published by American Chemical Society

### 总序号 267 / 274｜RE267
- ZoteroKey: 2655GVC6
- 相关性等级: A
- 发表年份: 2023
- 作者: Zhou, P.; Zhao, Z.; Sun, K.; Zhao, Q.; Xiao, F.; Fu, Y.; Li, H.-F.
- 标题: Machine learning guided cobalt-doping strategy for solid-state NASICON electrolytes
- 期刊: European Journal of Inorganic Chemistry
- DOI: 10.1002/ejic.202300382
- 摘要: The solid-state battery (SSB) is a promising direction to address the inherent safety problems in commercial batteries and energy storage systems. However, the development of SSBs is still hider of the low ionic conductivity of solid-state electrolytes. Based on a machine learning (ML) method, a cobalt-doping strategy was developed for the Na<inf>3.2</inf>Zr<inf>2</inf>Si<inf>2.2</inf>P<inf>0.8</inf>O<inf>12</inf> (NASICON) compound by training on NASICON-type solid electrolyte data. The cobalt-doping strategy efficiently improves the NASICONs’ ionic conductivity to ~2.63 mS/cm with low activation energy at ~0.245 eV. The grain-boundary ionic conductivity reaches ~11.00 mS/cm without extra densification of the pellet. The NASICON's structures were studied by the Rietveld and the bond-valence methods. The calculations and observed structural transitions confirm that the cobalt-doping strategy promotes the structural transition and adjusts the structure to a better performance state. The doping strategy predicted by the ML model is consistent with our experimental results, providing very useful guidance for improving ionic conductivity of NASICON electrolytes. © 2023 Wiley-VCH GmbH.

### 总序号 268 / 274｜RE268
- ZoteroKey: ES838ZTC
- 相关性等级: A
- 发表年份: 2024
- 作者: Zhou, R.; Luo, K.; Martin, S.W.; An, Q.
- 标题: Insights into lithium sulfide glass electrolyte structures and ionic conductivity via machine learning force field simulations
- 期刊: ACS Applied Materials & Interfaces
- DOI: 10.1021/acsami.4c00618
- 摘要: Sulfide-based solid electrolytes (SEs) are important for advancing all-solid-state batteries (ASSBs), primarily due to their high ionic conductivities and robust mechanical stability. Glassy SEs (GSEs) comprising mixed Si and P glass formers are particularly promising for their synthesis process and their ability to prevent lithium dendrite growth. However, to date, the complexity of their glassy structures hinders a complete understanding of the relationships between their structures and properties. This study introduces a new machine learning force field (ML-FF) tailored for lithium sulfide-based GSEs, enabling the exploration of their structural characteristics, mechanical properties, and lithium ionic conductivities. Using molecular dynamic (MD) simulations with this ML-FF, we explore the glass structures in varying compositions, including binary Li<inf>2</inf>S-SiS<inf>2</inf> and Li<inf>2</inf>S-P<inf>2</inf>S<inf>5</inf> as well as ternary Li<inf>2</inf>S-SiS<inf>2</inf>-P<inf>2</inf>S<inf>5</inf>. Our simulations yielded consistent results in terms of density, elastic modulus, radial distribution functions, and neutron structure factors compared to DFT and experimental work. Our findings reveal distinct local environments for Si and P within these glasses, with most Si atoms in edge-sharing configurations in Li<inf>2</inf>S-SiS<inf>2</inf> and a mix of corner- and edge-sharing tetrahedra in the ternary Li<inf>2</inf>S-SiS<inf>2</inf>-P<inf>2</inf>S<inf>5</inf> composition. For lithium ionic conductivity at 300 K, the 50Li<inf>2</inf>S-50SiS<inf>2</inf> glass displayed the lowest conductivity at 2.1 mS/cm, while the 75Li<inf>2</inf>S-25P<inf>2</inf>S<inf>5</inf> composition exhibited the highest conductivity at 3.6 mS/cm. The ternary glass showed a conductivity of 2.6 mS/cm, sitting between the two. Moreover, an in-depth analysis of lithium ion diffusion over the MD trajectory in the ternary glass demonstrated a significant correlation between diffusion pathways and the rotational dynamics of nearby SiS<inf>4</inf> or PS<inf>4</inf> tetrahedra. The ML-FF developed in this study provides an important tool for exploring a broad spectrum of solid-state and mixed former sulfide-based electrolytes. © 2024 American Chemical Society.

### 总序号 269 / 274｜RE269
- ZoteroKey: 72HEGKTH
- 相关性等级: D
- 发表年份: 2022
- 作者: 
- 标题: 4th international conference on graphene and novel nanomaterials, GNN 2022
- 期刊: 
- DOI: 
- 摘要: The proceedings contain 10 papers. The topics discussed include: development and evaluation of a high temperature and high salinity resistant rheological enhancer for water-based drilling fluids; an amphiphilic polymer as shale inhibitor in water-based drilling fluid; electrospun polyethylene oxide (PEO)-based composite polymeric nanofiber electrolyte for Li-metal battery; characterization of the electric transport properties of black phosphorous back-gated field-effect transistors; statistical numerical investigation of translational-rotational ultrafast image-based dynamic light scattering to measure a bimodal gaussian sample of cylindrical nanoparticles; effect of filament winding process parameters on interlaminar performance for CF/PP thermoplastic composite; recycling of the polymer composite fillers in amino alcohol medium; and composition and pharmacological analysis of loach mucus.

### 总序号 270 / 274｜RE270
- ZoteroKey: S9VBYXTV
- 相关性等级: C
- 发表年份: 2018
- 作者: 
- 标题: Lithium battery chemistry symposium 2018, held at AABC europe 2018
- 期刊: 
- DOI: 
- 摘要: The proceedings contain 78 papers. The topics discussed include: vehicle electrification: is the path to mass market open?; transport regulations for Li-ion batteries and the impact on the automotive market; alternative battery chemistries - developments and challenges; implications of cycle stability of silicon alloy anodes on driving range, costs and business models of electric vehicles; the development of solid state batteries through combinatorial synthesis and high throughput screening; electrolytes and electrode interphases in lithium-ion batteries; silicon-dominant anodes in electromobility chemistries for extreme fast charge capable batteries; and an industrial view on challenges of solid electrolytes for solid state batteries.

### 总序号 271 / 274｜RE271
- ZoteroKey: GHCPZW8G
- 相关性等级: D
- 发表年份: 2014
- 作者: 
- 标题: International conference on vehicle and mechanical engineering and information technology, VMEIT 2014
- 期刊: Applied Mechanics and Materials
- DOI: 
- 摘要: The proceedings contain 1058 papers. The special focus in this conference is on Vehicle and Mechanical Engineering and Information Technology. The topics include: Stretching and chamfering finite element analysis of rotor loose compaction based on DEFORM; viscoelastic circumferential SH wave in graded hollow cylinders; the optimization model for vehicle routing program based on travel time reliability; aerodynamic characteristics and trajectory of projectile with a deflectable nose; the effects of pressure and humidity variations on pressure drop of the draw resistance standard rod; the improved modal analysis of driving shaft for machine tool based on finite element model; the ducted propeller design and hydrodynamic performance analysis; stress analysis of Morse's taper shaft of slewing ring detection device; research on the load balance of helicopter; the numerical simulation of LCM in dual-scale porous fiber medium flow at constant pressure; structural analysis based on coefficient reduced-basis method; stress analysis and optimization design of gantry beam; simulation research on the transient characteristics of permanent magnet synchronous motor based on the SVPWM; dynamic and kinematic analysis and numerical simulation of elbow-bar mechanism in mechanical press; simple combined industrial manipulator for mechanical processing; analysis on the effects of cooling water velocity on temperature rise of motorized spindle; design and research of electromagnetic drive pulley type downhole blowout preventer; finite element analysis for static stiffness of a crankshaft grinding machine tool; study on the influence of air resistance on the mechanical structure based on the theory of elastic-plastic mechanics; research on the influence of oil bulk modulus on performance of the hydraulic system coupling; tip clearance optimization of high speed engine pump based on simulation and experimental verification; dynamics analysis of vehicle rollover test based on SAE J2114; stability analysis of bridge crane hoists; improvement of mine hoisting equipment upgrade; dynamic characteristics of aircraft landing gear; study on the method to simulate the service life of vehicle based on biological population; research on maintenance strategy of coal mining vehicle based on RCM; discussion on 3D print model and technology; research and analysis of the matching calculation of subcompact cooling system; design of globoidal indexing cam mechanism CAD system; height adjustable machine with parallel jaw; the study of blanking frequency effect on the acceleration performance of impact testing machine rotor; valve plate for piston pump cavitation problem with the damp groove structural optimization; effects of tip clearance size on flowfield in a low-speed axial compressor rotor; stress analysis of the press cage in screw press by finite element method; optimization design of engine mounting system; simulation of artificial lighting comfort of cab for high-speed train; atmospheric resistance perturbation analysis of spacecraft orbit; modification of Spalart-Allmaras turbulence model for predicting S825 airfoil aerodynamic performance; stochastic fatigue reliability analysis for torsion shaft of military tracked vehicles; research the influence of part state sliding surface on SMC chattering; three dimensional simulation of the heat dissipation of an automotive radiator based on porous media method; experiment for a parallel hydraulic hybrid terminal tractor; a study on simulation of vibration source excited by engine; cycloid pinwheel planet drive nonlinear meshing stiffness calculation and analysis; research on hydraulic system contamination in different wear stages based on factor analysis; study of the high heels shape characteristics based on the Kansei engineering; research of mining heavy-duty dump truck turning shaft fracture based on workbench; structural optimization of multi-shaft transmission box; research on the key technologies for EMU carbody design CAD system based on pro/toolkit; design of the splitting and taking pest machine; modeling for vehicles' safe driving behavior for pavements damage; the generation of cracks in hydraulic turbine blades and the instances; simulation on the issue of one-dimension elastic stress pulse in SHTB bar; research on supercharging performance of 190 series 6-cylinder gas engine; study of dynamic simulation on driving system and modeling motor for electric drive application of armored vehicles; structure design and mechanical analysis on a large spaceborne flat seam antenna; front axle finite element analysis of low floor bus; experimental research on vibration reduction and life extension of large precision NC machine tool based on particle damping; study on the optimization of bending frequencies of railway vehicle car body; a study on the development status and direction of food machinery; research and match of light truck cab-mount system; characteristic of corrosive damages about aircraft structures in service; analysis on fatigue of hinge sleeve in cubic press based on ANSYS; vibration study on the modal of the control valve; an analytical model for evaluating wind turbine types; research on longitudinal static stability for VFSW tailless configuration UAV; influence of cavity shape on aerodynamic noise by a hybrid LES-FWH method; calculation of fluid flow field and thermal field for air-to-air cooled medium motor; simulation and analysis on the pendulum rod bearing linear mechanism; global optimal design and dynamic validation of an independent double wishbone air suspension using genetic algorithm; the analysis of screening principle and screening machine design based on the particle kinematics; the application of the numerical simulation technology in double-wall air compressor forming parts; a novel multi-block OFDM structure for vehicular communications; study on the sand/dust inject approach in sand/dust test system; the analysis on crash worthiness of frame for cab-over-engine medium bus; numerical calculation of slamming pressure on wet-deck of trimaran; analysis of factors of affecting pump efficiency in low permeability oil field; numerical simulation of flow around a cylinder under different Reynolds number; bar and plate EGR cooler simulation and experimental verification; the motion planning research of bionic worming crawling; research of case-based teaching of electrical and electronic technology; design of an initialization circuit used in phase change memory chip; research of storage failure mechanism on JZX-10M aeronautic sealed relay; review on external system equivalent method of power systems electromagnetic transients simulation; description of semantic web service in wind power plant based on OWL-S; simulation of secondary equipment lightning protection in EHV substation based on ATP; the implemention of a digital SSB modulator based on folding transformation; research of shear force during spent fuel reprocessing shearing process; power distributing network client query methods based on tree structure database; performance simulation of an EM-based iterative receiver for underwater acoustic OFDM system; a design for clock synchronization using CPPLL; design and realization of a full digitalization GMSK modem on FPGA; design of integrated circuit of electronic musical instruments and leakage protection device; automatic regulating system model of thermal power plant based on single loop feedback control; the control system design of current-to-voltage converter circuit based on SCM-PC system; design optimization of a chip-size microchannel heat sink for high power devices; a novel method to fabricate high aspect ratio microcoils; the research of routing algorithm based on DSP routing module in medium-voltage power line communication; the discussion of condition-based maintenance on mine cable.

### 总序号 272 / 274｜RE272
- ZoteroKey: D2IUSRAQ
- 相关性等级: C
- 发表年份: 2014
- 作者: 
- 标题: 2013 3rd international conference on advanced materials and engineering materials 2013, CAMEM 2013
- 期刊: Advanced Materials Research
- DOI: 
- 摘要: The proceedings contain 173 papers. The special focus in this conference is on Advanced Materials and Engineering Materials. The topics include: Synthesis, crystal structure and antibacterial activity of 4-hydroxy-benzaldehyde benzoyl hydrazone; study on scale inhibition performance of modified polyaspartic acid; artificial ceramic metamaterial with meshed grid structure for radome application; research on the adsorption law of the titanium dioxide photocatalyst to the dye; morphology-driven stark shift switching in Ge/Si type-II heterointerfaces; laser-induced copper deposition from solution; the research on re-design of ceramic products; synthesis and characterization of hydroxyapatite powder from natural gypsum rock; thermal class evaluation of glass net used for transformer; molecular dynamics simulation of void structures in vitreous silica; a geometry method for calculating the fiber diameter reduction in melt blowing; a study on application of surfactants in cemented carbides ball milling; novel approach to studying local electrochemical processes inside cavities; ultrasonic-assisted electroless plating of silver nanoparticles on carbon nanotubes; preparation and characterization of polypropylene/MMT nanocomposites; application of smart nanomaterials in rheumatism drug delivery systems; the plasmonic nanostructures applied in the photovoltaic cell; preparation of peg functionalized nanoparticles for drug delivery to cancer cells; curing kinetics analysis and properties researches of cyanate composites; fundamental research of guide sleeves in 3D weaving composites; properties of thermoplastic blends with polypropylene and collagen hydrolizate; characterisation of hand-cast polysiloxane-silica sheet composite; thermal conductivity cyanate ester resin composites filled with boron nitride; morphology and graphitization of the worn surface of C/C composite with rough lamination/smooth lamination/resin carbon as matrix precursor; the application of molecularly imprinted polymers to solid-phase extraction; effect of doping cerium oxide on microwave absorbing properties of polyaniline/Al-alloy foams composite materials; research on application of fractal theory for SiO<inf>2</inf>/UPR granular composites; research on the ignition performances of the titanium composite SCB; effects of milling techniques and calcinations temperature on the composite cathode powder LSCF-SDC carbonate; hybrid fluorescent-magnetic polymeric particles for biomedical applications; synthesis and characterization of an experimental light-curing dental resinous monomer; surface characteristics of Indonesian cortical bone screw; effect of strontium on microstructure and mechanical properties of semi-solid A356 Al alloy; microstructure evolution of nickel aluminum bronze alloy during compression at elevated temperatures; effect of the long natural aging on the precipitation sequence in Al-Mg-Si alloy; study on electrochemical noise of N80 steel in NaCl solution by wavelet analysis and equivalent circuit theory; corrosion behavior of austenitic stainless steel in high sulphate content; influences of H<inf>2</inf>SO<inf>4</inf> and NaCl concentrations on stress corrosion cracking of AISI 304 stainless steel; wear and frictional behaviour of metals; an evaluation of the fire performance of H-section made of ordinary strength structural steels by differences of length; effect of VC addition on microstructure and mechanical properties of ultrafine grained WC-Co alloys; separation of trace heavy metal ions from leaching liquor of low-grade pyrolusite with pyrite and H<inf>2</inf>SO<inf>4</inf>; metallic layer reflectance analysis using design of experiment; the application of starch - sodium alginate composite coating on transparent paper for food packaging; scanning electron microscopic studies of carbonized rice husk and apricot stone; influences of different surface treatments on titanium substrate to HA/TiO<inf>2</inf> bioactive coatings; hydrophilic silica thin film formed using dimethyl silicone oil and ozone; preparation of ion implanted porous silica thin film; deposition time variation analysis on indium tin oxide film; research on the influence of temperature and humidity to asphalt pavement seedless detection technology; numerical simulation of influence of aggregate-mortar interface on fracture toughness of concrete; compressive and tensile strength of two-stage concrete; study of the same curing condition of large volume concrete based on maturity methods; fiber reinforced concrete frame shaking table test; influence of superplasticizer and water cement ratio on rheological characteristics of fresh self-compacting concrete; experimental research on mechanical properties of basalt fiber reinforced reactive powder concrete; load bearing capacity tests of mechanical joining on timber-concrete beam; experimental research on cutting temperature of AISI 1045 in high speed milling process; monitoring welding discontinuities with fuzzy control chart; the cutting residual stress included in the surface integrity; influence of the intermediate annealing on deformation ability of the cold rolled ring; effect on the grinding performance by the different elements of the auxiliary material; design of the face structure of the grinding-driller based on deform-3D; calculation method for interference value in metal joining structure; simulation of HDIs behaviors in the plasma arc cold hearth melting process; numerical study on normal stress distributions in a single-lap adhesive joint; analysis of the sustainable construction concept of the vernacular materials; reinforced round timber joints under static and cyclic loading; productivity analysis of fractured well in tight oil reservoir; research status and development trend of steel-bamboo composite structure; calculation of electron state's change around the corner of spin interference device in the semiconductor; energy assessment for China nuclear waste based on energy harvesting; the research and application based on removable high-precision DC weak current sensor; backward-wave property in left-handed materials; output characteristic analysis of partially shaded back surface of bifacial photovoltaic solar module; impact of spectral irradiance distribution and temperature on concentrator photovoltaic system; research of epsilon-negative material and its electromagnetic shielding effect; simulation of voltage scaling aware mobile battery charge controller sensor on FPGA; LED heat dissipation analysis using composite based cylindrical slug; effects of heat slug shapes on the heat dissipation of high power LED; high power LED heat dissipation comparison analysis via aluminum and copper slug; study on the properties of W-Al<inf>2</inf>O<inf>3</inf> solar energy selective absorbing coating prepared by magnetron sputtering; study on the microstructure of solar selective absorbing coating prepared by magnetron sputtering and lithium mobility in lithium-montmorillonite/poly(ethylene oxide) electrolytes.

### 总序号 273 / 274｜RE273
- ZoteroKey: TUR2V254
- 相关性等级: D
- 发表年份: 2013
- 作者: 
- 标题: 2013 international conference on MEMS and mechanics, MEMSM 2013
- 期刊: Advanced Materials Research
- DOI: 
- 摘要: The proceedings contain 111 papers. The special focus in this conference is on Advanced Materials, Mechatronics, industrial Robotics and Automation, Machine Vision, Sensor Technology, Microelectronic Technology, Integrated Circuit Technology, Measure Control Technologies and Intelligent Systems, Transmission and Control of Fluid, Mechanical Control and Information Processing Technology, Embedded System, Advanced Forming Manufacturing and Equipment, NEMS/MEMS Technology and Equipment, Micro-Electronic Packaging Technology and Equipment, Advanced NC Techniques and Equipment, Power and Fluid Machinery, Energy Machinery and Equipment, Construction Machinery and Equipment, Mechanical Engineering, Industrial Electronics. The topics include: new mortar for clay masonry structures; effect of strain rate on mechanical properties of pure iron; determining of corrosion resistance of alloyed earth plateproduced by new electro deposition method; cross shaped hydroforming process comparing of finite element methodand practical works; iron oxide materials for positive electrodes of lithium and lithium-ion batteries; biomolecule-assisted synthesis of CoS microclusters with well-aligned nanoflakes; fabrication of nanoporous copper electrodes for electrocatalytic oxidation of methanol; time-dependent behavior of high performance fiber-reinforced concrete; photothermal response in semiconducting microcantilevers produced by laser excitation; dynamic analysis of steel and dural drill rods; thermal degradation of epoxy resins containing copper compounds; thermal degradation of hemp treated with guanidine carbonate; numerical simulation of small-scale explosion in dry sand; synthesis of PMMA-b-PS block copolymer by emulsion ATRP and its self-assembly property; nanostructured graphenes and metal oxides for fuel cell and battery applications; formation of polymer brushes with diblock copolymers on a planar surface; experimental study of gas humidity on the dielectric barrier discharge influence; characristics of shape memory composites combined with shape memory alloy and shape memory polymer; an eigenexpansion method in 2D viscoelastic materials; metal flow velocity in an intake port in the process of die casting; integrative analysis of the injection molding process and mechanical behavior of plastic part; characteristics of electrochemical machining passive films on stainless steel S304; experiment study of pulse electrochemical finishing of GCr15 bearing steel; stress intensity factors and weight function for internal surface faults in cylindrical vessels; study of solidus velocity on porosity formation in A201 aluminum alloy castings; the experimental and numerical investigation on the mechanical properties of metallic foil; using the theory of spline function to implement the optimal dispatch for mechanical arm; thermoelastic damping in laminated composite circular microplate resonators; analytic model and FEM characterization of two piezoresistive microphone membrane; research on a wavelet filtering method of the fiber optic gyroscope based on EMD; design optimization of MEMS based LLC tunable resonant converter for power supplies on chip; a novel bidirectional Z-shaped thermally actuated RF MEMS switch for multiple-beam antenna array; microfabrication and characterization of stack coupled inductor coils for magnetic sensors and actuators; MEMS accelerometer design optimization using genetic algorithm; perspective of parallel simulation in mechatronic systems - metal cutting; design and verification of a ''Soft'' eFPGA using new method; designing and performance assessment for sensor color interpolation; a research on x-trans patterned CMOS; efficient color configurations for sensors; a soft decision making model for detail preservation; optimal bit plane arrangement for image size-performance tradeoff; electromechanical properties of vertically aligned carbon nanotube; embedded system for detection, recognition and classification of traffic signs; design and research of low-energy consumption sensor nodes in a smart-scene system; design and manufacture of ultra-small chip power inductor; experimental investigations upon the electrical resistance of microcontacts; fault current limiter based on series voltage source inverter; design of a total monitoring system for air drilling process; finite element analysis of rubber sealing ring resilience behavior; determination of attack angle and tilt angle of a cutting pick; methodology for determining the propagation speed of the hydraulic shock in the pipes; shape optimization of 3D mechanical systems using metamodels; numerical simulation of dust dispersion in 5 L vessel; process design of composite concrete for CNC machine tool bed; green redesign of CKA6150 numerical control lathe; large deflection analysis of non-hinged arch; virtual health monitoring system for wing structure; rigid body motion conversion due to collision; optimal control of the rotor system motion; parameters and applications of noise-gates; a summary of research on the Linux operating system; a new method of time series piecewise linear representation; pulse exposure timing control mechanism of X-Ray machine; detection of the network intrusion under IPV6; a new type of function projective synchronization of nonautonomous chaotic system; the geomagnetic chart's drawing based on normal kriging method; research on Siemens PLC pulse control and a floorplanning algorithm with minimum total length wires.

### 总序号 274 / 274｜RE274
- ZoteroKey: LN2N7ZNK
- 相关性等级: C
- 发表年份: 2013
- 作者: 
- 标题: 2012 international conference on advanced materials engineering and technology, ICAMET 2012
- 期刊: Advanced Materials Research
- DOI: 
- 摘要: The proceedings contain 201 papers. The special focus in this conference is on Advanced Materials Engineering and Technology. The topics include: Preparation and possible agricultural applications of polymer hydrogel composite as soil conditioner; structural study on lithium-barium borophosphate glasses using infrared and raman spectroscopy; application of biological-based antifungal agent for controlling the growth of wood decaying fungi of rubberwood; the effect of ultrasonic treatment and gamma radiation on the thermal conductivity of TPNR hybrid nanocomposites; mixed photocatalyst for sustainable concrete construction; utilization of raw gypsum as hydrated filler in bagasse particleboard bonded with a formaldehyde-free epoxidized natural rubber adhesive; comparing the seismic performance of beam-column joints with and without SFRC when subjected to cyclic loading; the impact of mechanical vibration on the hardening of metallic surface; the carbon black sonofication effects on vulcanisate properties of natural rubber; mechanical properties of engineered cementitious composite with palm oil fuel ash as a supplementary binder; effect of different olive stone particle size on the yield and surface area of activated carbon production; a study of fe-based composite coating fabricated by the self-propagating high temperature synthesis; characteristics of treated palm oil fuel ash and its effects on properties of high strength concrete; synthesis of nano-structured Ni-Co-Al hydrotalcites and derived mixed oxides; dimensional effect on DIBL in silicon nanowire transistors; method of search and rescue in dipterocarp forest using GPS technology; ionic conductivity and dielectric properties of plasticized polyacrylonitrile based solid polymer electrolyte films; investigation of vanadium oxide thin film deposited by sputtering for electrochromic applications; effect of modified natural rubber on properties of thermoplastic natural rubber based on Co-polyamide blends; shrinkage characteristics of green engineered cementitious composites with varying palm oil fuel ash contents and water-binder ratios; fusion bonding of carbon fiber reinforced epoxy laminates; effects of feeding angles and cutting speeds of a mower knife with serrated edges on the pulverization of sweet potato vines; the role of silica fume in the adhesion of concrete restoration systems; optimization of material removal rate in EDM using Taguchi method; rheological properties of zirconia toughened alumina powder for ceramic injection molding; the study of the surface morphology of PVDF/MgO nanocomposites thin films; optical properties and antibacterial bioactivity of ZnO nanopowder annealed in different ambient; evaluation of silica fume effect on compressive strength of structural lightweight concrete containing LECA as lightweight aggregate; improvement of hydrophobicity of urea modified tapioca starch film with lignin for slow release fertilizer; quantitative evaluation of the relationship between tensile crack and shear movement in concrete beams; an overview current application of artificial neural network in concrete; numerical and experimental studies on extrusion of fan-shaped shell of magnesium alloy; viscosity effect on piezoelectric actuated nozzle in generating micro droplet; parameter optimerization for photo polymerization of microstereolithography; characterization of titanium dioxide nanopowder synthesized by sol gel grinding method; isolation and characterization of cellulose producing bacterial strain from orange pulp; evaluation on the thermal conductivity of sand-cement blocks with kenaf fiber; char strength of wool fibre reinforced epoxy-based intumescent coatings (FRIC); preparation and characterization of rice husk powder incorporated natural rubber latex foam; effect of ball milling parameters on the synthesization of carbon nanotube aluminium nano composite; low temperature catalytic steam gasification of waste palm trunk by pottasium carbonate supported on perovskite oxide; experimental investigation on the shear behaviour of concrete beams reinforced with GFRP reinforcement bars; quality evaluation of cold embossed hole based on profile measurement technique; the effect of pH on zinc phosphate coating morphology and its corrosion resistance on mild steel; development of lubricants evaluation for different friction laws by using rigid-plastic finite element method; energy absorption characteristics of interface modified GFRP laminates under low velocity impact; effect of post-heated concrete cylinders repaired with CFRP reinforcement; study on performance and characteristic of microorganisms in a waste-to-energy system; study of cold rotary forming by using rigid-plastic finite element method; the evaluation of high calcium green polymeric concrete; effect of blockage size on pipe vibration; review of extraction of silica from agricultural wastes using acid leaching treatment; study on milling periods on the iron mill scale particle size and properties; potential application of palm ash as a raw materials in production of green glass; experimental of wood gasification in suction biomass gasifier and fabrication of nanowire using ash trimming technique.