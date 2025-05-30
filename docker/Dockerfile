FROM python:3.12-bullseye

ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1
ENV DEBIAN_FRONTEND noninteractive

RUN apt-get update
RUN wget https://github.com/wkhtmltopdf/packaging/releases/download/0.12.6.1-2/wkhtmltox_0.12.6.1-2.bullseye_amd64.deb
RUN apt install -fy ./wkhtmltox_0.12.6.1-2.bullseye_amd64.deb
RUN cp /usr/local/bin/wkhtmltopdf /usr/bin/
RUN cp /usr/local/bin/wkhtmltoimage /usr/bin/

WORKDIR /app
COPY ../requirements.txt .
RUN pip install -r requirements.txt

COPY .. .

RUN useradd -m -s /bin/bash usr && chown -R usr:usr /app
USER usr

CMD ["uvicorn", "main:app", "--reload", "--host", "0.0.0.0", "--port", "80"]
