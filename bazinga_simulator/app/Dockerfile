FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
# COPY flag.txt .
# COPY robots.txt .
RUN pip install -r requirements.txt
COPY . .

# RUN apt-get update && apt-get install -y --no-install-recommends \
#     gcc \
#     libc6-dev \
#     binutils \
#     && rm -rf /var/lib/apt/lists/*


# RUN gcc flag.c -o read_flag \
#     && strip read_flag

RUN pip install --no-cache-dir -r requirements.txt

RUN playwright install


RUN playwright install-deps chromium

# RUN chown root:root read_flag && chmod 4755 read_flag

# RUN chown root:root flag.txt && chmod 400 flag.txt


CMD ["python", "app.py"]
