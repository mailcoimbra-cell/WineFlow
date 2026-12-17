# WineFlow · Recolha de preços

O workflow WineFlow é acionado ao instalar ou alterar o motor no ramo main. Também aceita uma execução manual no separador Actions. O horário previsto é 00h17, 06h17, 12h17 e 18h17 UTC. O GitHub pode atrasar ou omitir uma execução.

O processo consulta páginas públicas do Continente, Pingo Doce, Auchan e Granvine. A seleção de marcas está em scan.py e extra.txt. A cobertura inclui páginas de destaque e páginas ordenadas por preço. A identificação é aproximada quando o ano está ausente. As embalagens ambíguas devem ser verificadas na loja.

A recolha só publica se tiver pelo menos 35 referências, cinco por supermercado e 70% do número de vinhos da última versão. A aplicação apresenta a última recolha válida. O histórico guarda a última leitura de cada dia dos últimos 90 dias em Lisboa. A versão publicada no Git pode conservar revisões anteriores.

Os preços e fotografias são públicos. Nenhuma lista pessoal de favoritos é enviada ao GitHub. O workflow usa o token temporário do GitHub com permissões de escrita em conteúdos e issues. Requer Issues e Actions ativos e permissão para publicar no ramo main.

Para receber alertas, abre a conversa WineFlow · Oportunidades excecionais no separador Issues, seleciona Subscribe e configura as notificações na tua conta GitHub. Os alertas cobrem diferenças de 50% ou 50 € e quedas de 30% na mediana histórica. Em caso de erro de recolha, consulta Actions e volta a executar o workflow após resolver a causa.
