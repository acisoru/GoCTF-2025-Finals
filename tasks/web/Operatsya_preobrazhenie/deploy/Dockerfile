FROM python:3.12
LABEL authors="maxtheyoung"

WORKDIR /app

COPY flag.txt /

RUN wget https://download.imagemagick.org/archive/releases/ImageMagick-7.1.0-49.tar.xz && \
    tar -xvf ImageMagick-7.1.0-49.tar.xz && \
    cd ImageMagick-7.1.0-49 && \
    ./configure --with-modules --enable-shared && \
    make -j$(nproc) && make install && ldconfig && \
    cd .. && rm -rf ImageMagick-7.1.0-49*

RUN mkdir -p /tmp/uploads && chmod 777 /tmp/uploads

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade -r requirements.txt

COPY /app .

RUN useradd -m slave
RUN chown -R slave:slave /app
USER slave

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8199"]

