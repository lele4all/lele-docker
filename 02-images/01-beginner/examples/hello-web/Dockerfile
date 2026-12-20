# Start from the official Python image, pinned to a minor version.
FROM python:3.15-slim

# All following instructions run in /app inside the image.
WORKDIR /app

# Copy the application from the build context into the image.
COPY app.py .

# Document the port the application listens on.
EXPOSE 8000

# The command a container runs when it starts.
CMD ["python", "app.py"]
