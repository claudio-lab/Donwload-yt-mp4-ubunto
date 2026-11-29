# YT MP4 Downloader

Aplicação simples para Ubuntu: cole URLs do YouTube e baixe os vídeos em MP4.

## Instalação

```bash
cd ~/Projects/yt-mp4
chmod +x install.sh update.sh
./install.sh
```

Depois abra **YT MP4 Downloader** no menu de aplicações, ou corra `./run.sh`.

## Como usar

1. Cole uma ou várias URLs (uma por linha) — o botão **Colar** usa a área de transferência.
2. Escolha a pasta de destino e a qualidade.
3. Clique em **Baixar MP4**.

## Problemas

- Se os downloads começarem a falhar, corra `./update.sh` (atualiza o yt-dlp).
- O `ffmpeg` é necessário para juntar vídeo e áudio em alta qualidade — o `install.sh` já o instala.

Use apenas para conteúdos que tem direito a baixar.
# Donwload-yt-mp4-ubunto
