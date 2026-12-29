## Para la versión en español 🇲🇽, haga clic [aquí](https://github.com/DanChitwood/plantas_tierra_trabajo/blob/main/README.md).

# The people behind North American agriculture: Mexican and Indigenous contributions to plants, land, and labor   

## Figure legends   

![Alt text](https://github.com/DanChitwood/plantas_tierra_trabajo/blob/main/FIGURE1/outputs/figures/FIGURE1_ENGLISH.png)   

**Figure 1: Functional and genetic diversity of maize. Data from CONABIO (2011).** For each degree of latitude and longitude, data is represented as a pie chart showing the proportion of A) primary maize races, B) polyculture or monoculture cropping system, C) if a polyculture system, different plants associated with maize, D) uses of maize, and E) different teosinte races. F) A scatter plot showing the precise locations of samples for maize (black) and teosinte (orange).   

![Alt text](https://github.com/DanChitwood/plantas_tierra_trabajo/blob/main/FIGURE2/outputs/figures/FIGURE2_ENGLISH.png)    

**Figure 2: Representation gap between agricultural land ownership and population.** Representation gap for US counties for A) Hispanic, B) Black or African American, C) American Indian or Alaska Native, D) Female, E) White, and F) Male populations. The border of the First Mexican Empire (1821) as described in the Adams-Onís treaty of 1819 is projected on the Hispanic map, the border of the 11 rebelling states of the Confederacy is projected onto the Black or African American map, the borders of Tribal Nations are projected onto the American Indian or Alaska Native map, and all these borders are projected onto the White map. Orange indicates under-representation and blue over-representation as indicated in the legend. Gray indicates omitted data.   

![Alt text](https://github.com/DanChitwood/plantas_tierra_trabajo/blob/main/FIGURE3/outputs/figures/FIGURE3_ENGLISH.png)    

**Figure 3: Mexican immigration to the United States, 2018 to 2023. Data from National Survey of Demographic Dynamics (ENADID) (INEGI , 2024).** From left to right, layers in a Sankey diagram indicating Mexican state of origin, region of initial arrival in the US, and final region of residence (including return to Mexico) at end of survey period. Labels and percentages are indicated.   

![Alt text](https://github.com/DanChitwood/plantas_tierra_trabajo/blob/main/FIGURE4/outputs/figures/FIGURE4_ENGLISH.png)    

**Figure 4: Demographics of United States agricultural labor, 2017 to 2022. Data from National Agricultural Workers Survey (NAWS) (U.S. Department of Labor, 2023).** From left to right, layers in a Sankey diagram indicating sex and Indigenous and immigration statuses, nationality, Mexican state of origin (if from Mexico), and location in the US at the time of survey. Labels and percentages are indicated.   

![Alt text](https://github.com/DanChitwood/plantas_tierra_trabajo/blob/main/FIGURE5/outputs/figures/FIGURE5_ENGLISH.png)  

**Figure 5: Major events in maize trade and immigration between the US and Mexico, 1890 to present.** A) Overall production of maize in millions of tonnes (signed log scale, solid line), overall net export for each country (dotted line), and bilateral net export (dashed line) between the US (lavender) and Mexico (orange). Data is from the Food and Agriculture Organization of the United Nations (FAO) (n.d.). B) Mexican immigration to the US as reported in U.S. Bureau of the Census (1944); pink solid line. Number of Bracero program workers as reported in McElroy & Gavett (1965); purple solid line. Number of issued H2A visas as reported in Bruno (2023); brown solid line. Non-citizen removals (blue), administrative returns (orange), enforced returns (green) and expulsions (red) for all individuals (solid line) and Mexican nationals (dotted line) are reported by Office of Homeland Security Statistics (n.d.). The number of people is shown in log scale. C) The same as the previous panel but with people shown in linear scale. Notable years are indicated: 1929 to 1939, the Great Depression; 1942 to 1964, the Bracero Program; 1952, the creation of H-2 visas through the Immigration and Nationality Act; 1986, the creation of H-2A visas through the Immigration Reform and Control Act; 1994, the start of the North American Free Trade Agreement (NAFTA).    

## Methods   

*Maize biodiversity, cropping systems, and uses*   

The diversity and distribution of primary maize races, monoculture and polyculture distribution, plants associated with maize polyculture, maize uses, and teosinte diversity were analyzed using data from CONABIO (2011). Records were standardized by converting sentinel and missing values to NaN, normalizing planting and harvest dates to day-of-year values, and binning coordinates into 1° latitude–longitude cells for pie-chart summaries alongside unbinned sample locations; all preprocessing and plotting details are documented in the accompanying code. All analyses were performed in Python using pandas (McKinney, 2010), numpy (Harris et al., 2020), and matplotlib (Hunter, 2007), with state boundary polygons loaded via GeoPandas (Fleischmann et al., 2026).   

*Representation gap between agricultural land ownership and population*   

Agricultural land ownership was measured by the United States Department of Agriculture (USDA) National Agricultural Statistics Survey (NASS) for 2022 (USDA, n.d.). The NASS data is made through a variety of surveys, satellite imagery, and field data. It only includes places producing and selling (or normally selling) $1,000 or more of agricultural products annually. Both hired and unpaid family workers are counted, but contract labor is generally excluded. Population demographics were determined from the United States Census Bureau American Community Survey, 5-year data, for 2018 through 2022 (U.S. Census Bureau, 2023). Census sentinel missing-value codes were replaced by NaN and harmonized to match NASS county keys. To determine the representation gap, for each county, for each demographic, the percent difference between land ownership (from NASS data; USDA, n.d.) and the population (from census data; U.S. Census Bureau, 2023) was determined, plotted on a symmetric diverging scale centered at zero. Counties for which there were omitted data in either dataset or cartographic discrepancies were not considered.   

US county and tribal nations borders are both taken from the United States Census Bureau Cartographic Boundary website (U.S. Census Bureau, n.d.). The approximate northern boundary of the First Mexican Empire (1821) was reconstructed from geographic landmarks described in the 1819 Adams–Onís Treaty, including the Sabine River, Red River, 100th meridian, Arkansas River, its headwaters, and the 42nd parallel to the Pacific coast. Coordinates were approximated from modern geographic locations to generate a rough boundary for plotting. The Confederate States of America were represented by the 11 states that seceded: Alabama, Arkansas, Florida, Georgia, Louisiana, Mississippi, North Carolina, South Carolina, Tennessee, Texas, and Virginia.   

*Mexican migration and US agricultural labor flows*   

Migration flows from Mexico to the United States were derived from National Survey of Demographic Dynamics (ENADID) 2023 (the TMIGRANTE.csv dataset; INEGI, 2024) using household expansion weights (fac_hog), retaining U.S.-bound records and imputing missing current residence from return status or initial U.S. state before grouping into the top 10 Mexican states and six continental U.S. regions. U.S. agricultural workforce flows were derived from National Agricultural Workers Survey (datasets NAWS_A2E1103 and NAWS_F2Y1103; U.S. Department of Labor, 2023) pooled across fiscal periods 2017–2018, 2019–2020, and 2021–2022 using respondent sampling weights (PWTYCRD), excluding records with missing/non-answer origin or demographic codes. In both figures, layer percentages reflect shares of weighted totals within each layer. Full filtering, harmonization, and rendering details are documented in the accompanying scripts.   

*Timeline of major events in maize trade and immigration between the US and Mexico*   

Multiple sources of data were combined into a common timeline. The oldest source of data used was the total number of non-citizen removals from the US (Table 39, which included removal data starting in 1892) and administrative return, enforced return, and expulsion numbers starting at later dates (Office of Homeland Security Statistics, n.d.). Statistics for Mexican nationals specifically were restricted to 2013 onwards (Tables 34d, 40d, and 42d; Office of Homeland Security Statistics, n.d.). Early numbers of Mexican immigrants were available by decade starting in the 1890s and total numbers of immigrants were divided among ten years for plotting (U.S. Bureau of the Census; 1944). Total numbers of Bracero Program workers and H-2A visas issued by year are derived from McElroy & Gavett (1965) and Bruno (2023), respectively. Maize production and overall export data going back to 1961 and bilateral trade data between the US and Mexico starting from 1986 are from Food and Agriculture Organization of the United Nations (FAO) (n.d.).   

## References    

Bruno, A. (2023) H-2A and H-2B Temporary Worker Visas: Policy and Related Issues (CRS Report R44849). Washington, DC: Congressional Research Service. Available at: https://www.congress.gov/crs-product/R44849#_Ref476218318 (Accessed: 13 December 2026).   

CONABIO. 2011. Proyecto Global de Maíces Nativos. Comisión Nacional para el Conocimiento y Uso de la Biodiversidad; Instituto Nacional de Investigaciones Forestales, Agrícolas y Pecuarias; Instituto Nacional de Ecología y cambio Climático. México. https://biodiversidad.gob.mx/diversidad/proyectoMaices. Base Maíces Nativos 2011 (xlsx) downloaded on 12 December 2026.   

Fleischmann, M., Van den Bossche, J., Jordahl, K., Richards, M.J., McBride, J., Wasserman, J., Ward, B. and Wolf, L.J., 2026. GeoPandas: Fundamental data structures for vector spatial data in Python. Computers, Environment and Urban Systems, 130, p.102495.   

Food and Agriculture Organization of the United Nations (FAO) (n.d.) FAOSTAT. Available at: https://www.fao.org/faostat/en/#data (Accessed: 12 December 2026).  

Harris, C.R., Millman, K.J., Van Der Walt, S.J., Gommers, R., Virtanen, P., Cournapeau, D., Wieser, E., Taylor, J., Berg, S., Smith, N.J. and Kern, R., 2020. Array programming with NumPy. Nature, 585(7825), pp.357-362.   

Hunter, J.D., 2007. Matplotlib: A 2D graphics environment. Computing in science & engineering, 9(3), pp.90-95.   

McElroy, R.C. and Gavett, E.E., 1965. Termination of the Bracero Program: Some Effects on Farm Labor and Migrant Housing Needs. Agricultural Economic Report No. 77. Washington, D.C.: U.S. Department of Agriculture, Economic Research Service. Available at: https://doi.org/10.22004/ag.econ.307309 (Accessed 13 December 2026).   

McKinney, W., 2010. Data structures for statistical computing in Python. scipy, 445(1), pp.51-56.   

National Institute of Statistics and Geography (INEGI) (2024) National Survey of Demographic Dynamics (ENADID) 2023. Aguascalientes: INEGI. Available at: https://en.www.inegi.org.mx/programas/enadid/2023/ (Accessed: 27 November 2026).   

Office of Homeland Security Statistics (n.d.) Immigration enforcement actions. Available at: https://ohss.dhs.gov/ (Accessed: 13 December 2026).    

U.S. Bureau of the Census (1944) Statistical abstract of the United States: 1943. 65th edn. Washington, DC: U.S. Government Printing Office. Available at: https://www.census.gov/library/publications/1944/compendia/1943statab.html (Accessed: 13 December 2026).   

U.S. Census Bureau (2023) American Community Survey 5-Year Data 2022. Available at: https://www.census.gov/data/developers/data-sets/acs-5year/2022.html (Accessed: 4 April 2026).    

U.S. Census Bureau (n.d.) Cartographic boundary files - shapefile. Available at: https://www.census.gov/geographies/mapping-files/time-series/geo/carto-boundary-file.html (Accessed: 14 March 2026).    

U.S. Department of Labor (2023) National Agricultural Workers Survey (NAWS) Public Access Data (NAWSPAD), Fiscal Years 1989–2022. Available at: https://www.dol.gov/agencies/eta/national-agricultural-workers-survey/data (Accessed: 14 March 2026).    

United States Department of Agriculture (n.d.) Quick stats database. Available at: https://quickstats.nass.usda.gov/ (Accessed: 21 March 2026).    
