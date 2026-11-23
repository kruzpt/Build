# Mealheiro Caldeirão de Ouro com Duende — V1

Primeira versão funcional baseada no duende multicolor fornecido. O ficheiro
original foi preservado integralmente em `source/duende-original-multicolor.3mf`.

![Pré-visualização da geometria real](../../designs/mealheiro-caldeirao-duende-v1-preview.png)

## Dimensões e construção

- Corpo do caldeirão: aproximadamente 140 mm de diâmetro e 112 mm de altura.
- Parede nominal: 3 mm; interior verdadeiramente oco.
- Ranhura superior: 45 × 5 mm, ligada diretamente ao interior.
- Abertura inferior: 80 mm.
- Rosca: passo 3,2 mm, 2,55 voltas e folga radial nominal de 0,3 mm.
- Duende: escala uniforme 1,15, altura resultante aproximada de 64,76 mm.
- Quatro filamentos preservados: verde, preto, pele/dourado e laranja.

## Ficheiros principais

- `mealheiro-caldeirao-duende-v1.blend`: projeto Blender editável.
- `build_geometry.py`: fonte paramétrica do caldeirão e da rosca.
- `build_3mf.py`: montagem 3MF que preserva as 737 854 faces pintadas do duende.
- `stl/caldeirao_corpo.stl`
- `stl/caldeirao_ouro.stl`
- `stl/tampa_roscada.stl`
- `stl/duende-original.stl`
- `stl/teste_rosca_femea.stl` e `stl/teste_rosca_macho.stl`
- [`downloads/mealheiro-caldeirao-duende-v1-Snapmaker-U1.3mf`](../../downloads/mealheiro-caldeirao-duende-v1-Snapmaker-U1.3mf)

## Estado de validação

O corpo, ouro, tampa e peças de teste são watertight e têm orientação
consistente. O 3MF reabriu como arquivo válido e mantém a pintura original do
duende. A posição do duende no rebordo é provisória até uma revisão visual no
Snapmaker Orca.

A rosca **não está fisicamente validada**. Imprimir primeiro o par de teste e
ajustar `radial_clearance_mm` se necessário. O 3MF não inclui um perfil de
impressora inventado; selecionar a Snapmaker U1 e os filamentos instalados ao
abrir no slicer.

O STL do duende é uma cópia geométrica monocromática para compatibilidade. A
pintura multicolor autoritativa está no 3MF original e no 3MF final.
