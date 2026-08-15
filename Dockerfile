# dockerfile template from lab
# ODBC Driver for sql server on debian-based distributions from:
# https://learn.microsoft.com/en-us/sql/connect/odbc/linux-mac/installing-the-microsoft-odbc-driver-for-sql-server?view=sql-server-ver17&tabs=alpine18-install%2Cdebian17-install%2Cdebian8-install%2Credhat7-13-install%2Crhel7-offline
# under: Microsoft ODBC 18 Debian

FROM python:3.11-bullseye

# Install Microsoft SQL Server requirements
ENV ACCEPT_EULA=Y
RUN apt-get update -y \
  && apt-get install -y --no-install-recommends \
    curl gcc g++ gnupg unixodbc unixodbc-dev odbcinst \
  && curl -sSL -O https://packages.microsoft.com/config/debian/$(grep VERSION_ID /etc/os-release | cut -d '"' -f 2 | cut -d '.' -f 1)/packages-microsoft-prod.deb \
  && dpkg -i packages-microsoft-prod.deb \
  && rm packages-microsoft-prod.deb \
  && apt-get update -y \
  && ACCEPT_EULA=Y apt-get install -y msodbcsql18 \
  && apt-get -y clean

# Set working directory
WORKDIR /app

# Copy all files to /app directory
COPY . .

# Upgrade pip, install requirements & clean up to reduce image size

RUN pip install --upgrade pip \
 && pip install -r requirements.txt \
 && apt-get -y clean

# Expose port 8000
EXPOSE 8000

# Run the application
CMD ["python", "app/app.py"]
