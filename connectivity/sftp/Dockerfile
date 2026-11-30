FROM alpine:3.20
RUN apk add --no-cache openssh-server openssh-sftp-server \
 && ssh-keygen -A \
 && adduser -D -h /home/itk itk \
 && mkdir -p /home/itk/indir /home/itk/outdir /home/itk/logdir && chown -R itk /home/itk
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh
EXPOSE 22
ENTRYPOINT ["/entrypoint.sh"]
