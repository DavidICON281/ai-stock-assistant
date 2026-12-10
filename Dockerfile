# Start from a small computer that already has Python 3.10 (same as the laptop)
FROM python:3.10-slim

# LightGBM needs this system library to run
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Run the app as a normal user (Hugging Face recommends this for safety)
RUN useradd -m -u 1000 user
USER user
ENV PATH="/home/user/.local/bin:$PATH"
WORKDIR /app

# Install the exact library versions first
COPY --chown=user requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the app code, the model and the demo shop
COPY --chown=user . .

# Start the app on port 7860 (the port Hugging Face opens to the internet)
EXPOSE 7860
CMD ["streamlit", "run", "app.py", "--server.port=7860", "--server.address=0.0.0.0"]