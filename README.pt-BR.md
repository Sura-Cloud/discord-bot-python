# Bot do Discord em Python

Um bot pequeno do Discord, pronto para rodar e fácil de mudar. Ele responde em português ou inglês, conforme o aplicativo de cada pessoa. Cabe no plano Free da Sura.

## Colocar no ar

1. Pegue um token: crie uma aplicação no [Discord Developer Portal](https://discord.com/developers/applications), abra **Bot** e clique em **Reset Token**.
2. Publique esta pasta na [Sura](https://suracloud.dev) e ponha o token na variável `DISCORD_TOKEN`.
3. Ponha o bot no seu servidor: no portal, abra **OAuth2**, marque `bot` e `applications.commands` e abra o link gerado. Depois digite `/ajuda` no servidor.

Nunca coloque o token no código: quem tem o token controla o bot.

## Rodar no seu computador

```sh
pip install -r requirements.txt
DISCORD_TOKEN=... python bot.py
```

## Deixar do seu jeito

Os comandos e o que o bot diz estão em `bot.py`. Copie um comando, mude e publique de novo.
