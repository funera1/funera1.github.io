# Base image: Ruby with necessary dependencies for Jekyll
FROM ruby:3.2

# Install dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    nodejs \
    python3 \
    python3-venv \
    && rm -rf /var/lib/apt/lists/*


# Keep BibTeX parsing outside Jekyll so GitHub Pages can use generated JSON.
COPY scripts/bibliography-requirements.txt /tmp/bibliography-requirements.txt
RUN python3 -m venv /opt/bibliography && \
    /opt/bibliography/bin/pip install --no-cache-dir -r /tmp/bibliography-requirements.txt
ENV BIBLIOGRAPHY_PYTHON=/opt/bibliography/bin/python

# Create a non-root user with UID 1000
RUN groupadd -g 1000 vscode && \
    useradd -m -u 1000 -g vscode vscode

# Set the working directory
WORKDIR /usr/src/app

# Set permissions for the working directory
RUN chown -R vscode:vscode /usr/src/app

# Switch to the non-root user
USER vscode

# Copy Gemfile into the container (necessary for `bundle install`)
COPY Gemfile ./



# Install bundler and dependencies
RUN gem install connection_pool:2.5.0
RUN gem install bundler:2.3.26
RUN bundle install

# Command to serve the Jekyll site
CMD ["sh", "scripts/site.sh", "serve", "-H", "0.0.0.0", "-w", "--config", "_config.yml,_config_docker.yml"]
