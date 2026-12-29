## For the English version 🇺🇸, click [here](https://github.com/DanChitwood/plantas_tierra_trabajo/blob/main/README_EN.md).


# Las personas detrás de la agricultura de América del Norte: contribuciones mexicanas e indígenas a las plantas, la tierra y el trabajo     

## Leyendas de las figuras     

![Alt text](https://github.com/DanChitwood/plantas_tierra_trabajo/blob/main/FIGURE1/outputs/figures/FIGURE1_ESPANOL.png)    

**Figura 1: Diversidad funcional y genética del maíz. Datos de CONABIO (2011).** Para cada grado de latitud y longitud, los datos se representan mediante un gráfico circular que muestra la proporción de A) raza primaria de maíz, B) sistema de cultivo (policultivo o monocultivo), C) en el caso de policultivo, distintas plantas asociadas con el maíz, D) usos del maíz y E) distintas razas de teocintle. F) Un gráfico de dispersión que muestra la ubicación precisa de los registros de maíz (negro) y de teocintle (naranja).     

![Alt text](https://github.com/DanChitwood/plantas_tierra_trabajo/blob/main/FIGURE2/outputs/figures/FIGURE2_ESPANOL.png)     

**Figura 2: Brecha de representación entre la tenencia de tierras agrícolas y la población.** Brecha de representación en los condados de los Estados Unidos para las poblaciones A) hispana, B) negra o afroamericana, C) indígena americana o nativa de Alaska, D) femenina, E) blanca y F) masculina. El límite del Primer Imperio Mexicano (1821), según lo descrito en el Tratado Adams-Onís de 1819, se proyecta sobre el mapa de la población hispana; el límite de los 11 estados que se rebelaron y formaron la Confederación se proyecta sobre el mapa de la población negra o afroamericana; los límites de las naciones tribales se proyectan sobre el mapa de la población indígena americana o nativa de Alaska; y todos estos límites se proyectan sobre el mapa de la población blanca. El naranja indica subrepresentación y el azul sobrerrepresentación, como se indica en la leyenda. El gris indica datos omitidos.     

![Alt text](https://github.com/DanChitwood/plantas_tierra_trabajo/blob/main/FIGURE3/outputs/figures/FIGURE3_ESPANOL.png)      

**Figura 3: Inmigración mexicana hacia Estados Unidos, 2018 a 2023. Datos de la Encuesta Nacional de la Dinámica Demográfica (ENADID) (INEGI, 2024).** De izquierda a derecha, las capas de un diagrama de Sankey indican el estado de origen en México, la región de llegada inicial en EE. UU. y la región de residencia final (incluido el retorno a México) al final del período de la encuesta. Se indican etiquetas y porcentajes.     

![Alt text](https://github.com/DanChitwood/plantas_tierra_trabajo/blob/main/FIGURE4/outputs/figures/FIGURE4_ESPANOL.png)      

**Figura 4: Demografía de la mano de obra agrícola en Estados Unidos, 2017 a 2022. Datos de la Encuesta Nacional de Trabajadores Agrícolas (NAWS) (U.S. Department of Labor, 2023).** De izquierda a derecha, las capas de un diagrama de Sankey indican sexo y condición indígena y migratoria, nacionalidad, estado de origen en México (si proviene de México) y ubicación en EE. UU. al momento de la encuesta. Se indican etiquetas y porcentajes.     

![Alt text](https://github.com/DanChitwood/plantas_tierra_trabajo/blob/main/FIGURE5/outputs/figures/FIGURE5_ESPANOL.png)    

**​​Figura 5: Eventos principales en el comercio de maíz y la migración entre EE. UU. y México, desde 1890 hasta la actualidad.** A) Producción total de maíz en millones de toneladas (escala log con signo, línea sólida), exportación neta total de cada país (línea punteada) y exportación neta bilateral (línea discontinua) entre EE. UU. (lavanda) y México (naranja). Los datos provienen de la Organización de las Naciones Unidas para la Alimentación y la Agricultura (FAO) (s. f.). B) Inmigración mexicana a EE. UU. según lo reportado en U.S. Bureau of the Census (1944); línea sólida rosa. Número de trabajadores del programa Bracero según McElroy y Gavett (1965); línea sólida morada. Número de visas H-2A emitidas según Bruno (2023); línea sólida marrón. Las deportaciones de no ciudadanos (azul), los retornos administrativos (naranja), los retornos forzados (verde) y las expulsiones (rojo), tanto para todas las personas (línea sólida) como para personas de nacionalidad mexicana (línea punteada), son reportadas por la Office of Homeland Security Statistics (s. f.). El número de personas se muestra en escala log. C) Igual que el panel anterior, pero con el número de personas en escala lineal. Se señalan años destacados: 1929 a 1939, la Gran Depresión; 1942 a 1964, el Programa Bracero; 1952, la creación de las visas H-2 mediante la Ley de Inmigración y Nacionalidad; 1986, la creación de las visas H-2A mediante la Ley de Reforma y Control de la Inmigración; 1994, el inicio del Tratado de Libre Comercio de América del Norte (TLCAN).     


## Métodos     

​​*Biodiversidad, sistemas de cultivo y usos del maíz.*     

La diversidad y distribución de la raza primaria de maíz, la distribución de monocultivo y policultivo, las plantas asociadas al maíz en policultivo, los usos del maíz y la diversidad de teocintle se analizaron utilizando datos de CONABIO (2011). Los registros se estandarizaron convirtiendo valores centinela y faltantes en NaN, normalizando las fechas de siembra y cosecha a días del año y agrupando las coordenadas en celdas de 1° de latitud y longitud para los resúmenes en gráficos circulares, junto con las ubicaciones de muestras sin agrupar; todos los detalles de preprocesamiento y graficación se documentan en el código adjunto. Todos los análisis se realizaron en Python usando pandas (McKinney, 2010), numpy (Harris et al., 2020) y matplotlib (Hunter, 2007), con los polígonos de límites estatales cargados mediante GeoPandas (Fleischmann et al., 2026).  

*Brecha de representación entre la tenencia de tierras agrícolas y la población*   

La tenencia de tierras agrícolas se midió mediante el Servicio Nacional de Estadísticas Agrícolas (NASS) del Departamento de Agricultura de los Estados Unidos (USDA) para 2022 (USDA, s. f.). Los datos del NASS se elaboran a partir de diversas encuestas, imágenes satelitales y datos de campo. Solo incluyen unidades que producen y venden (o normalmente venden) $1,000 o más de productos agrícolas al año. Se contabilizan tanto los trabajadores contratados como los familiares no remunerados, pero la mano de obra por contrato suele excluirse. La demografía poblacional se determinó a partir de los datos quinquenales (2018–2022) de la Encuesta sobre la Comunidad Estadounidense (ACS) de la Oficina del Censo de los Estados Unidos (U.S. Census Bureau, 2023). Los códigos centinela de valores faltantes del Censo se reemplazaron por NaN y se armonizaron para coincidir con las claves de condado del NASS. Para determinar la brecha de representación, en cada condado y para cada grupo demográfico, se calculó la diferencia porcentual entre la tenencia de tierras (a partir de los datos del NASS; USDA, s. f.) y la población (a partir de los datos del Censo; U.S. Census Bureau, 2023), graficada en una escala divergente simétrica centrada en cero. No se consideraron los condados con datos omitidos en cualquiera de los conjuntos ni las discrepancias cartográficas.  

Los límites de los condados de EE. UU. y de las naciones tribales se obtuvieron del sitio web de límites cartográficos de la Oficina del Censo de los Estados Unidos (U.S. Census Bureau, s. f.). El límite norte aproximado del Primer Imperio Mexicano (1821) se reconstruyó a partir de referencias geográficas descritas en el Tratado Adams–Onís de 1819, incluidos el río Sabina, el río Rojo, el meridiano 100, el río Arkansas, sus cabeceras y el paralelo 42 hasta la costa del Pacífico. Las coordenadas se aproximaron a partir de ubicaciones geográficas modernas para generar un contorno aproximado para graficar. Los Estados Confederados de América se representaron mediante los 11 estados que se separaron: Alabama, Arkansas, Florida, Georgia, Luisiana, Misisipi, Carolina del Norte, Carolina del Sur, Tennessee, Texas y Virginia.  

*Flujos de migración mexicana y de mano de obra agrícola en EE. UU.*   

Los flujos de migración desde México hacia Estados Unidos se obtuvieron a partir de la Encuesta Nacional de la Dinámica Demográfica (ENADID) 2023 (conjunto de datos TMIGRANTE.csv; INEGI, 2024) utilizando los factores de expansión del hogar (fac_hog), conservando los registros con destino a Estados Unidos e imputando la residencia actual faltante a partir del estatus de retorno o del estado inicial en EE. UU. antes de agruparlos en los 10 principales estados mexicanos y las seis regiones continentales de EE. UU. Los flujos de la fuerza laboral agrícola en EE. UU. se obtuvieron a partir de la Encuesta Nacional de Trabajadores Agrícolas (conjuntos de datos NAWS_A2E1103 y NAWS_F2Y1103; U.S. Department of Labor, 2023), agrupados en los períodos fiscales 2017–2018, 2019–2020 y 2021–2022 mediante las ponderaciones muestrales de los encuestados (PWTYCRD), excluyendo los registros con códigos de origen o demográficos faltantes o sin respuesta. En ambas figuras, los porcentajes de cada capa reflejan las proporciones de los totales ponderados dentro de cada capa. Todos los detalles de filtrado, armonización y representación gráfica se documentan en los scripts adjuntos.  

*Cronología de eventos principales en el comercio de maíz y la migración entre EE. UU. y México*  

Se combinaron múltiples fuentes de datos en una cronología común. La fuente de datos más antigua utilizada fue el número total de deportaciones de no ciudadanos desde EE. UU. (Cuadro 39, que incluyó datos de deportaciones a partir de 1892) y las cifras de retornos administrativos, retornos forzados y expulsiones a partir de fechas posteriores (Office of Homeland Security Statistics, s. f.). Las estadísticas específicas para personas de nacionalidad mexicana se restringieron a partir de 2013 (Cuadros 34d, 40d y 42d; Office of Homeland Security Statistics, s. f.). Las cifras tempranas de inmigrantes mexicanos estaban disponibles por década a partir de la década de 1890 y el número total de inmigrantes se dividió entre diez años para graficarse (U.S. Bureau of the Census, 1944). El número total de trabajadores del Programa Bracero y de visas H-2A emitidas por año provienen de McElroy y Gavett (1965) y Bruno (2023), respectivamente. Los datos de producción de maíz y exportación total que se remontan a 1961, así como los datos de comercio bilateral entre EE. UU. y México a partir de 1986, provienen de la Organización de las Naciones Unidas para la Alimentación y la Agricultura (FAO) (s. f.).   

## Referencias   

Bruno, A. (2023) H-2A and H-2B Temporary Worker Visas: Policy and Related Issues (CRS Report R44849). Washington, DC: Congressional Research Service. Available at: https://www.congress.gov/crs-product/R44849#_Ref476218318 (Accessed: 13 December 2026).   

CONABIO. 2011. Proyecto Global de Maíces Nativos. Comisión Nacional para el Conocimiento y Uso de la Biodiversidad; Instituto Nacional de Investigaciones Forestales, Agrícolas y Pecuarias; Instituto Nacional de Ecología y cambio Climático. México. https://biodiversidad.gob.mx/diversidad/proyectoMaices. Base Maíces Nativos 2011 (xlsx) downloaded on 12 December 2026.   

Fleischmann, M., Van den Bossche, J., Jordahl, K., Richards, M.J., McBride, J., Wasserman, J., Ward, B. and Wolf, L.J., 2026. GeoPandas: Fundamental data structures for vector spatial data in Python. Computers, Environment and Urban Systems, 130, p.102495.   

Food and Agriculture Organization of the United Nations (FAO) (n.d.) FAOSTAT. Available at: https://www.fao.org/faostat/en/#data (Accessed: 12 December 2026)   

Harris, C.R., Millman, K.J., Van Der Walt, S.J., Gommers, R., Virtanen, P., Cournapeau, D., Wieser, E., Taylor, J., Berg, S., Smith, N.J. and Kern, R., 2020. Array programming with NumPy. Nature, 585(7825), pp.357-362.   

Hunter, J.D., 2007. Matplotlib: A 2D graphics environment. Computing in science & engineering, 9(3), pp.90-95.   

McElroy, R.C. and Gavett, E.E., 1965. Termination of the Bracero Program: Some Effects on Farm Labor and Migrant Housing Needs. Agricultural Economic Report No. 77. Washington, D.C.: U.S. Department of Agriculture, Economic Research Service. Available at: https://doi.org/10.22004/ag.econ.307309 (Accessed 13 December 2026).   

McKinney, W., 2010. Data structures for statistical computing in Python. scipy, 445(1), pp.51-56.   

National Institute of Statistics and Geography (INEGI) (2024) National Survey of Demographic Dynamics (ENADID) 2023. Aguascalientes: INEGI. Available at: https://en.www.inegi.org.mx/programas/enadid/2023/ (Accessed: 27 November 2026)   

Office of Homeland Security Statistics (n.d.) Immigration enforcement actions. Available at: https://ohss.dhs.gov/ (Accessed: 13 December 2026).   

U.S. Bureau of the Census (1944) Statistical abstract of the United States: 1943. 65th edn. Washington, DC: U.S. Government Printing Office. Available at: https://www.census.gov/library/publications/1944/compendia/1943statab.html (Accessed: 13 December 2026)   

U.S. Census Bureau (2023) American Community Survey 5-Year Data 2022. Available at: https://www.census.gov/data/developers/data-sets/acs-5year/2022.html (Accessed: 4 April 2026).   

U.S. Census Bureau (n.d.) Cartographic boundary files - shapefile. Available at: https://www.census.gov/geographies/mapping-files/time-series/geo/carto-boundary-file.html (Accessed: 14 March 2026).   

U.S. Department of Labor (2023) National Agricultural Workers Survey (NAWS) Public Access Data (NAWSPAD), Fiscal Years 1989–2022. Available at: https://www.dol.gov/agencies/eta/national-agricultural-workers-survey/data (Accessed: 14 March 2026).   

United States Department of Agriculture (n.d.) Quick stats database. Available at: https://quickstats.nass.usda.gov/ (Accessed: 21 March 2026).   
