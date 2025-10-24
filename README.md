# CSM Speech Generation API - RunPod Serverless Deployment

This repository contains a serverless deployment of the Sesame CSM (Conversational Speech Generation Model) on RunPod. The API allows you to generate speech from text with conversational context using the official CSM model from [SesameAILabs/csm](https://github.com/SesameAILabs/csm).

## Features

- **Serverless deployment** on RunPod with automatic scaling
- **FastAPI-based** REST API with automatic documentation
- **Context-aware speech generation** using conversation history
- **Base64 audio encoding** for easy integration
- **Health monitoring** with built-in health checks
- **GPU-optimized** for fast inference
- **Direct integration** with official CSM model from GitHub

## Model Information

- **Model**: Sesame CSM 1B (Conversational Speech Generation Model)
- **Source**: [SesameAILabs/csm](https://github.com/SesameAILabs/csm) - Official repository
- **Capabilities**: Generates natural speech from text with conversational context
- **GPU Requirements**: Recommended A100 or H100 for optimal performance
- **Installation**: Uses the official CSM model directly from GitHub

## API Endpoints

### Health Check
```
GET /health
```
Returns the health status of the model and deployment.

### Generate Speech
```
POST /generate
```

**Request Body:**
```json
{
  "text": "Hello, how are you doing today?",
  "speaker": 1,
  "context": [
    {
      "text": "Hey how are you doing.",
      "speaker": 0,
      "audio": "base64_encoded_audio_data"
    }
  ],
  "max_audio_length_ms": 10000
}
```

**Response:**
```json
{
  "audio": "base64_encoded_audio_output",
  "sample_rate": 24000,
  "duration_ms": 2500.5
}
```

## Deployment on RunPod

### Prerequisites

1. **RunPod Account**: Sign up at [runpod.io](https://runpod.io)
2. **Docker Hub Account**: For container registry
3. **GitHub Repository**: This repository

### Step 1: Build and Push Docker Image

1. **Clone this repository:**
   ```bash
   git clone <your-repo-url>
   cd ttsrunpod
   ```

2. **Set your Docker Hub username:**
   ```bash
   export DOCKER_USERNAME="yourusername"
   ```

3. **Build and push using the deployment script:**
   ```bash
   ./deploy.sh
   ```

   Or manually:
   ```bash
   docker build -t yourusername/csm-serverless:latest .
   docker push yourusername/csm-serverless:latest
   ```

### Step 2: Deploy on RunPod

1. **Login to RunPod** and navigate to **Serverless GPUs**

2. **Create New Endpoint:**
   - Click "Create New Endpoint"
   - Select GPU: **A100 (80GB)** or **H100** (recommended for CSM)
   - Enter Docker image: `yourusername/csm-serverless:latest`
   - Set health check route: `/health`
   - Configure environment variables (if needed)
   - Click "Create"

3. **Wait for Deployment:**
   - RunPod will automatically pull and deploy your container
   - Monitor the deployment status in the dashboard
   - Note the endpoint URL once deployment is complete

### Step 3: Test Your Deployment

```bash
# Health check
curl https://your-endpoint-url.run.app/health

# Generate speech
curl -X POST https://your-endpoint-url.run.app/generate \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Hello, this is a test of the CSM speech generation model.",
    "speaker": 1,
    "max_audio_length_ms": 5000
  }'
```

## Usage Examples

### Python Client

```python
import requests
import base64
import io
import torchaudio

# API endpoint
endpoint = "https://your-endpoint-url.run.app"

# Generate speech
response = requests.post(f"{endpoint}/generate", json={
    "text": "Hello, how are you doing?",
    "speaker": 1,
    "max_audio_length_ms": 10000
})

if response.status_code == 200:
    data = response.json()
    
    # Decode audio
    audio_bytes = base64.b64decode(data["audio"])
    
    # Save audio file
    with open("output.wav", "wb") as f:
        f.write(audio_bytes)
    
    print(f"Generated {data['duration_ms']}ms of audio at {data['sample_rate']}Hz")
```

### JavaScript/Node.js Client

```javascript
const axios = require('axios');
const fs = require('fs');

async function generateSpeech() {
    try {
        const response = await axios.post('https://your-endpoint-url.run.app/generate', {
            text: "Hello, this is a test of the CSM model.",
            speaker: 1,
            max_audio_length_ms: 5000
        });
        
        // Decode and save audio
        const audioBuffer = Buffer.from(response.data.audio, 'base64');
        fs.writeFileSync('output.wav', audioBuffer);
        
        console.log(`Generated ${response.data.duration_ms}ms of audio`);
    } catch (error) {
        console.error('Error:', error.response?.data || error.message);
    }
}

generateSpeech();
```

## Configuration

### Environment Variables

- `CUDA_VISIBLE_DEVICES`: GPU device selection
- `MODEL_CACHE_DIR`: Directory for model caching
- `MAX_AUDIO_LENGTH_MS`: Maximum audio length in milliseconds

### GPU Recommendations

- **A100 (80GB)**: Best for production workloads
- **H100**: Maximum performance for high-demand applications
- **A10**: Cost-effective for development and testing

## Cost Optimization

- **Pay-per-second billing**: Only pay for active inference time
- **Automatic scaling**: Handles traffic spikes efficiently
- **Cold start optimization**: FlashBoot technology for fast startup
- **Smart caching**: Consider implementing response caching for repeated requests

## Monitoring and Analytics

RunPod provides real-time analytics for:
- Request latency
- GPU utilization
- Cost tracking
- Error rates
- Concurrent requests

## Troubleshooting

### Common Issues

1. **Model loading failures**: Check GPU memory and model size
2. **Timeout errors**: Increase `max_audio_length_ms` or optimize model
3. **Cold start delays**: Use FlashBoot-enabled GPUs
4. **Memory issues**: Consider using smaller model variants

### Debug Endpoints

- `GET /health`: Check model status
- `GET /docs`: API documentation
- `GET /`: Basic endpoint information

## Security Considerations

- **Rate limiting**: Implement rate limiting for production use
- **Authentication**: Add API keys or authentication as needed
- **Input validation**: Validate all input parameters
- **Resource limits**: Set appropriate limits on audio length and context

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is licensed under the Apache 2.0 License - see the [LICENSE](LICENSE) file for details.

## Support

- **RunPod Documentation**: [docs.runpod.io](https://docs.runpod.io)
- **CSM Model Repository**: [github.com/SesameAILabs/csm](https://github.com/SesameAILabs/csm)
- **Issues**: Create an issue in this repository

## How It Works

This deployment uses the official CSM model directly from the [SesameAILabs/csm](https://github.com/SesameAILabs/csm) repository:

1. **Dockerfile** clones the official CSM repository and installs it
2. **app.py** imports and uses the `load_csm_1b` function from the official generator
3. **API endpoints** provide a REST interface to the CSM model
4. **RunPod** handles the serverless deployment and scaling

## Model Installation

The Docker container automatically:
- Clones the official CSM repository from GitHub
- Installs all CSM dependencies using `pip install -e .`
- Sets up the proper environment variables
- Loads the model using the official `load_csm_1b` function

## Acknowledgments

- [Sesame AI Labs](https://github.com/SesameAILabs) for the CSM model
- [RunPod](https://runpod.io) for serverless GPU infrastructure
- The open-source community for various dependencies
