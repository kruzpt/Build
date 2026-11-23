# Mealheiro Caldeirão com Duende — V2 (montagem visual)

Esta versão serve exclusivamente para aprovação visual. O duende original da
Meshy foi mantido e posicionado sentado na borda, com as pernas no exterior.

## Correção do 3MF

Na V1, os quatro componentes externos reutilizavam o mesmo `objectid=1`. O
importador da Snapmaker/Orca resolvia essas referências como o primeiro objeto,
originando várias cópias do caldeirão e ocultando o duende. Na V2, corpo, ouro,
tampa e duende estão **inline** no mesmo ficheiro, com IDs únicos 1–4, uma
montagem e uma única instância de impressão.

O duende conserva os 737 854 atributos `paint_color` do 3MF original. O Blender
é usado apenas para validar geometria, posição e composição; por isso apresenta
o duende numa cor de referência, não a pintura facetada do slicer.

## Estado

- Corpo, ouro e tampa: watertight e winding consistent.
- Montagem: uma instância, sem caminhos externos ou caldeirões duplicados.
- Importação no Snapmaker Orca: ainda não validada.
- Rosca, pinos e layout final de impressão: não aprovados nem finalizados.

O próximo passo só deve começar depois da aprovação das cinco vistas reais.
