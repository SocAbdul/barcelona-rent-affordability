# Guía rápida: ¿qué barrio de Barcelona puedes pagar? (datos oficiales)

Datos de contratos de alquiler nuevos registrados en el INCASÒL (Generalitat
de Catalunya / Ajuntament de Barcelona), año 2025. No son precios de anuncios:
son contratos reales firmados.

## Las cifras clave

- Alquiler medio de un contrato nuevo en Barcelona en 2025: **1.135 €/mes**.
  En 2014 era 688 € (+65% en 11 años).
- Regla orientativa del 30%: para que 1.135 € sea el 30% de tus ingresos,
  tu hogar necesita unos **3.782 € netos al mes**.
- Con **2.200 € netos** de hogar, tu presupuesto al 30% es 660 €: solo
  encaja la media de **5 de los 73 barrios** (Ciutat Meridiana 601 € y
  la Trinitat Nova 636 € son los dos con muestra sólida; los otros tres
  tienen pocos contratos y medias inestables).
- Barrio más caro: les Tres Torres, 2.014 €. Más barato con muestra sólida:
  Ciutat Meridiana, 601 €.
- Fuera de Barcelona (2025): Santa Coloma de Gramenet 687 €, Ripollet 730 €,
  Montcada i Reixac 731 €, Cornellà 793 €, l'Hospitalet 840 €,
  Badalona 965 €.

## Cómo usarlo sin ser técnico

1. Calcula el 30% de los ingresos netos mensuales de tu hogar.
2. Mira la tabla `data/derived/affordability_by_neighbourhood.csv` y busca
   barrios cuya media 2025 quede por debajo de ese número.
3. Recuerda: es una media de contratos nuevos. Un piso concreto puede costar
   mucho más o menos según tamaño, estado y calle. Y el 30% es una regla
   orientativa, no una ley: cada hogar decide su margen.

## Avisos honestos

- Barrios pequeños (Can Peguera, Torre Baró, Vallbona, la Clota, Baró de
  Viver, la Marina del Prat Vermell) tienen pocos contratos: su media salta
  de un año a otro. Están marcados en la tabla.
- La renta disponible por persona es de 2023 y el alquiler de 2025; su
  comparación es orientativa.
- Fuentes y método completos en el README del repositorio. Licencia de esta
  guía: CC BY 4.0 (cita a Abdullah Fasih y a las fuentes oficiales).
