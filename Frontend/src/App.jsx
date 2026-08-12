import React, { useState } from 'react'
import {
  MapPin,
  ShieldCheck,
  CloudRain,
  Droplets,
  Gauge,
  Thermometer,
  Wind,
  TrendingUp,
  ClipboardList,
  Info,
  ChevronDown,
  RefreshCw
} from 'lucide-react'

// Location presets matching typical weather patterns
const LOCATIONS = [
  {
    name: 'Vadodara, Gujarat',
    lat: '22.3072° N',
    long: '73.1812° E',
    score: 99,
    probability: 98.79,
    riskLevel: 'HIGH',
    modelPrediction: 'Cloudburst',
    riskDescription: 'Very high probability of cloudburst conditions. Stay alert and take necessary precautions.',
    rainfall: 42.5,
    humidity: 94.0,
    pressure: 995.8,
    temperature: 29.5,
    windSpeed: 24.0,
    windGust: 35.0,
    insights: [
      'High humidity (94%) and low pressure (995.8 hPa) increase cloudburst risk.',
      'Wind gusts are strong, which may lead to severe weather conditions.',
      'Monitor the situation closely. Avoid travel to vulnerable areas.'
    ]
  },
  {
    name: 'Shimla, Himachal Pradesh',
    lat: '31.1048° N',
    long: '77.1734° E',
    score: 94,
    probability: 92.40,
    riskLevel: 'VERY HIGH',
    modelPrediction: 'Cloudburst',
    riskDescription: 'Critical risk of flash flooding and cloudburst in mountain slope areas. Immediate precautions advised.',
    rainfall: 58.0,
    humidity: 96.5,
    pressure: 991.2,
    temperature: 18.2,
    windSpeed: 28.5,
    windGust: 42.0,
    insights: [
      'Saturated air (96.5% humidity) combined with extreme low pressure (991.2 hPa).',
      'High elevation slope cloudburst signature detected by prediction model.',
      'High risk of landslides and localized flash flooding.'
    ]
  },
  {
    name: 'Dehradun, Uttarakhand',
    lat: '30.3165° N',
    long: '78.0322° E',
    score: 65,
    probability: 62.10,
    riskLevel: 'MODERATE',
    modelPrediction: 'Heavy Rain',
    riskDescription: 'Moderate cloudburst potential. Rain intensity expected to increase over the next 3 hours.',
    rainfall: 24.2,
    humidity: 78.0,
    pressure: 1002.4,
    temperature: 24.8,
    windSpeed: 14.5,
    windGust: 22.0,
    insights: [
      'Elevated humidity levels (78%) with steady atmospheric pressure.',
      'Modest wind speed indicating localized cloud buildup.',
      'Stay updated with local meteorological alerts.'
    ]
  },
  {
    name: 'Mumbai, Maharashtra',
    lat: '19.0760° N',
    long: '72.8777° E',
    score: 25,
    probability: 21.30,
    riskLevel: 'LOW',
    modelPrediction: 'Normal Rain',
    riskDescription: 'Low probability of cloudburst. Typical monsoon showers expected in coastal sectors.',
    rainfall: 12.0,
    humidity: 68.0,
    pressure: 1012.1,
    temperature: 31.0,
    windSpeed: 16.0,
    windGust: 20.0,
    insights: [
      'Atmospheric pressure is stable at 1012.1 hPa.',
      'Standard coastal wind currents with low cloud density.',
      'No immediate hazard identified.'
    ]
  }
]

export default function App() {
  const [selectedLocationIndex, setSelectedLocationIndex] = useState(0)
  const currentLocation = LOCATIONS[selectedLocationIndex]

  // State for location details & metrics
  const [latitude, setLatitude] = useState(currentLocation.lat)
  const [longitude, setLongitude] = useState(currentLocation.long)
  const [rainfall, setRainfall] = useState(currentLocation.rainfall)
  const [humidity, setHumidity] = useState(currentLocation.humidity)
  const [pressure, setPressure] = useState(currentLocation.pressure)
  const [temperature, setTemperature] = useState(currentLocation.temperature)
  const [windSpeed, setWindSpeed] = useState(currentLocation.windSpeed)
  const [windGust, setWindGust] = useState(currentLocation.windGust)
  
  const [score, setScore] = useState(currentLocation.score)
  const [probability, setProbability] = useState(currentLocation.probability)
  const [riskLevel, setRiskLevel] = useState(currentLocation.riskLevel)
  const [modelPrediction, setModelPrediction] = useState(currentLocation.modelPrediction)
  const [riskDescription, setRiskDescription] = useState(currentLocation.riskDescription)
  const [insights, setInsights] = useState(currentLocation.insights)

  const [isAnalyzing, setIsAnalyzing] = useState(false)

  // Handle location dropdown change
  const handleLocationChange = (e) => {
    const idx = parseInt(e.target.value, 10)
    setSelectedLocationIndex(idx)
    const loc = LOCATIONS[idx]
    setLatitude(loc.lat)
    setLongitude(loc.long)
    setRainfall(loc.rainfall)
    setHumidity(loc.humidity)
    setPressure(loc.pressure)
    setTemperature(loc.temperature)
    setWindSpeed(loc.windSpeed)
    setWindGust(loc.windGust)

    setScore(loc.score)
    setProbability(loc.probability)
    setRiskLevel(loc.riskLevel)
    setModelPrediction(loc.modelPrediction)
    setRiskDescription(loc.riskDescription)
    setInsights(loc.insights)
  }

  // Trigger analysis simulation
  const handleAnalyzeRisk = () => {
    setIsAnalyzing(true)
    setTimeout(() => {
      // Calculate dynamic score based on current inputs
      let calculatedScore = Math.min(100, Math.max(10, 
        Math.round((humidity * 0.4) + (rainfall * 0.8) + ((1015 - pressure) * 1.2) + (windGust * 0.4))
      ))
      
      let calcProb = (calculatedScore * 0.98).toFixed(2)
      let calcLevel = 'LOW'
      let calcPred = 'Normal Rain'
      let calcDesc = 'Low probability of cloudburst conditions.'

      if (calculatedScore >= 81) {
        calcLevel = 'VERY HIGH'
        calcPred = 'Cloudburst'
        calcDesc = 'Extreme cloudburst risk! Atmospheric conditions indicate cloud wall collapse.'
      } else if (calculatedScore >= 61) {
        calcLevel = 'HIGH'
        calcPred = 'Cloudburst'
        calcDesc = 'Very high probability of cloudburst conditions. Stay alert and take necessary precautions.'
      } else if (calculatedScore >= 31) {
        calcLevel = 'MODERATE'
        calcPred = 'Heavy Rain'
        calcDesc = 'Moderate risk of intense localized rainfall.'
      }

      setScore(calculatedScore)
      setProbability(parseFloat(calcProb))
      setRiskLevel(calcLevel)
      setModelPrediction(calcPred)
      setRiskDescription(calcDesc)

      setInsights([
        `Humidity level (${humidity}%) combined with pressure (${pressure} hPa) evaluated.`,
        `Wind gust readings (${windGust} km/h) indicate ${windGust > 30 ? 'severe atmospheric instability' : 'mild wind patterns'}.`,
        calculatedScore > 60 ? 'Monitor the situation closely. Avoid travel to vulnerable areas.' : 'Weather parameters within manageable boundaries.'
      ])

      setIsAnalyzing(false)
    }, 600)
  }

  // Circular gauge SVG parameters
  const radius = 70
  const circumference = 2 * Math.PI * radius
  const strokeDashoffset = circumference - (score / 100) * circumference

  return (
    <div style={{ maxWidth: '1280px', margin: '0 auto' }}>
      
      {/* HEADER SECTION */}
      <header style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '1.75rem' }}>
        <div>
          <h1 style={{ fontSize: '1.85rem', fontWeight: '800', letterSpacing: '-0.02em', color: '#ffffff' }}>
            DASHBOARD
          </h1>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem', marginTop: '0.2rem', fontWeight: '500' }}>
            Cloudburst Risk Prediction System
          </p>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
          <span>Last Updated: 17 May 2025, 10:30 AM</span>
          <div style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: '0.4rem',
            backgroundColor: '#0f2438',
            border: '1px solid #1d4ed8',
            color: '#38bdf8',
            padding: '0.25rem 0.65rem',
            borderRadius: '20px',
            fontWeight: '700',
            fontSize: '0.75rem',
            letterSpacing: '0.05em'
          }}>
            <span className="live-pulse"></span>
            LIVE
          </div>
        </div>
      </header>

      {/* CONTROL BAR ROW */}
      <div className="card" style={{ marginBottom: '1.5rem', padding: '1.25rem 1.5rem' }}>
        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr)) auto',
          gap: '1.25rem',
          alignItems: 'end'
        }}>
          
          {/* LOCATION SELECT */}
          <div>
            <label style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', fontSize: '0.75rem', fontWeight: '700', color: 'var(--text-secondary)', marginBottom: '0.5rem', letterSpacing: '0.05em' }}>
              <MapPin size={14} color="#38bdf8" />
              LOCATION
            </label>
            <div className="select-wrapper">
              <select className="input-field" value={selectedLocationIndex} onChange={handleLocationChange}>
                {LOCATIONS.map((loc, idx) => (
                  <option key={loc.name} value={idx} style={{ backgroundColor: '#0f172a', color: '#fff' }}>
                    {loc.name}
                  </option>
                ))}
              </select>
              <ChevronDown className="chevron" size={18} />
            </div>
          </div>

          {/* LATITUDE */}
          <div>
            <label style={{ display: 'block', fontSize: '0.75rem', fontWeight: '700', color: 'var(--text-secondary)', marginBottom: '0.5rem', letterSpacing: '0.05em' }}>
              LATITUDE
            </label>
            <input 
              type="text" 
              className="input-field" 
              value={latitude}
              onChange={(e) => setLatitude(e.target.value)} 
            />
          </div>

          {/* LONGITUDE */}
          <div>
            <label style={{ display: 'block', fontSize: '0.75rem', fontWeight: '700', color: 'var(--text-secondary)', marginBottom: '0.5rem', letterSpacing: '0.05em' }}>
              LONGITUDE
            </label>
            <input 
              type="text" 
              className="input-field" 
              value={longitude} 
              onChange={(e) => setLongitude(e.target.value)}
            />
          </div>

          {/* ANALYZE BUTTON */}
          <div style={{ alignSelf: 'end' }}>
            <button 
              className={`btn-analyze ${isAnalyzing ? 'loading' : ''}`}
              onClick={handleAnalyzeRisk}
              disabled={isAnalyzing}
            >
              {isAnalyzing ? (
                <>
                  <RefreshCw size={18} className="animate-spin" style={{ animation: 'spin 1s linear infinite' }} />
                  ANALYZING...
                </>
              ) : (
                <>
                  <TrendingUp size={18} />
                  ANALYZE RISK
                </>
              )}
            </button>
          </div>

        </div>
      </div>

      {/* TOP SECTION: CLOUDBURST RISK SCORE & PROBABILITY */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1.1fr', gap: '1.5rem', marginBottom: '1.5rem' }}>
        
        {/* CARD 1: RISK SCORE */}
        <div className="card" style={{ display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '1rem' }}>
            <ShieldCheck size={18} color="#38bdf8" />
            <h2 style={{ fontSize: '0.8rem', fontWeight: '700', color: 'var(--text-secondary)', letterSpacing: '0.05em' }}>
              CLOUDBURST RISK SCORE
            </h2>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '2rem', margin: '0.5rem 0' }}>
            {/* SVG Circular Donut Chart */}
            <div style={{ position: 'relative', width: '160px', height: '160px', flexShrink: 0 }}>
              <svg width="160" height="160" viewBox="0 0 180 180" style={{ transform: 'rotate(-90deg)' }}>
                {/* Background Ring */}
                <circle
                  cx="90"
                  cy="90"
                  r={radius}
                  stroke="#1e293b"
                  strokeWidth="16"
                  fill="transparent"
                />
                {/* Progress Ring */}
                <circle
                  className="gauge-circle"
                  cx="90"
                  cy="90"
                  r={radius}
                  stroke="#3b82f6"
                  strokeWidth="16"
                  fill="transparent"
                  strokeDasharray={circumference}
                  strokeDashoffset={strokeDashoffset}
                  strokeLinecap="round"
                  style={{ filter: 'drop-shadow(0 0 6px rgba(59, 130, 246, 0.6))' }}
                />
              </svg>
              {/* Inner score text */}
              <div style={{
                position: 'absolute',
                top: 0,
                left: 0,
                width: '100%',
                height: '100%',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                justifyContent: 'center'
              }}>
                <span style={{ fontSize: '2.6rem', fontWeight: '800', color: '#38bdf8', lineHeight: '1' }}>
                  {score}
                </span>
                <span style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginTop: '0.2rem', fontWeight: '600' }}>
                  / 100
                </span>
              </div>
            </div>

            {/* Risk Level Info */}
            <div style={{ borderLeft: '1px solid var(--card-border)', paddingLeft: '1.75rem', height: '100%', display: 'flex', flexDirection: 'column', justifyContent: 'center' }}>
              <span style={{ fontSize: '0.75rem', fontWeight: '700', color: 'var(--text-secondary)', letterSpacing: '0.05em' }}>
                RISK LEVEL
              </span>
              <h3 style={{ fontSize: '2.2rem', fontWeight: '800', color: '#3b82f6', margin: '0.2rem 0 0.5rem 0', letterSpacing: '-0.01em' }}>
                {riskLevel}
              </h3>
              <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', lineHeight: '1.45', maxWidth: '280px' }}>
                {riskDescription}
              </p>
            </div>
          </div>
        </div>

        {/* CARD 2: CLOUDBURST PROBABILITY */}
        <div className="card" style={{ display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
          <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.2rem' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <CloudRain size={20} color="#38bdf8" />
                <h2 style={{ fontSize: '0.8rem', fontWeight: '700', color: 'var(--text-secondary)', letterSpacing: '0.05em' }}>
                  CLOUDBURST PROBABILITY
                </h2>
              </div>
              <span style={{ fontSize: '2.4rem', fontWeight: '800', color: '#38bdf8' }}>
                {probability.toFixed(2)}%
              </span>
            </div>

            {/* Glowing progress bar */}
            <div style={{
              width: '100%',
              height: '10px',
              backgroundColor: '#1e293b',
              borderRadius: '6px',
              overflow: 'hidden',
              marginBottom: '1.5rem'
            }}>
              <div 
                className="progress-fill"
                style={{
                  width: `${probability}%`,
                  height: '100%',
                  background: 'linear-gradient(90deg, #2563eb, #38bdf8)',
                  borderRadius: '6px',
                  boxShadow: '0 0 12px rgba(56, 189, 248, 0.5)'
                }}
              />
            </div>
          </div>

          {/* Model Prediction Sub-card */}
          <div style={{
            backgroundColor: '#0c1524',
            border: '1px solid #1e2d45',
            borderRadius: '10px',
            padding: '1.2rem 1.5rem',
            display: 'flex',
            alignItems: 'center',
            gap: '1.5rem'
          }}>
            <CloudRain size={44} color="#3b82f6" />
            <div>
              <span style={{ fontSize: '0.75rem', fontWeight: '700', color: 'var(--text-secondary)', letterSpacing: '0.05em' }}>
                MODEL PREDICTION
              </span>
              <h3 style={{ fontSize: '1.75rem', fontWeight: '800', color: '#3b82f6', marginTop: '0.1rem' }}>
                {modelPrediction}
              </h3>
            </div>
          </div>

        </div>

      </div>

      {/* MIDDLE SECTION: 6 WEATHER METRIC CARDS */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(6, 1fr)',
        gap: '1rem',
        marginBottom: '1.5rem'
      }}>
        
        {/* Metric 1: Rainfall */}
        <div className="card" style={{ padding: '1.1rem 1rem', textAlign: 'center', display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0.4rem', color: 'var(--text-secondary)', marginBottom: '0.6rem' }}>
              <CloudRain size={18} color="#38bdf8" />
              <span style={{ fontSize: '0.7rem', fontWeight: '700', letterSpacing: '0.05em' }}>RAINFALL</span>
            </div>
            <div style={{ fontSize: '1.75rem', fontWeight: '800', color: '#ffffff' }}>
              {rainfall}
            </div>
            <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginTop: '0.1rem' }}>
              mm
            </div>
          </div>
          <div className="metric-accent-line" />
        </div>

        {/* Metric 2: Humidity */}
        <div className="card" style={{ padding: '1.1rem 1rem', textAlign: 'center', display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0.4rem', color: 'var(--text-secondary)', marginBottom: '0.6rem' }}>
              <Droplets size={18} color="#38bdf8" />
              <span style={{ fontSize: '0.7rem', fontWeight: '700', letterSpacing: '0.05em' }}>HUMIDITY</span>
            </div>
            <div style={{ fontSize: '1.75rem', fontWeight: '800', color: '#ffffff' }}>
              {humidity}
            </div>
            <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginTop: '0.1rem' }}>
              %
            </div>
          </div>
          <div className="metric-accent-line" />
        </div>

        {/* Metric 3: Pressure */}
        <div className="card" style={{ padding: '1.1rem 1rem', textAlign: 'center', display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0.4rem', color: 'var(--text-secondary)', marginBottom: '0.6rem' }}>
              <Gauge size={18} color="#38bdf8" />
              <span style={{ fontSize: '0.7rem', fontWeight: '700', letterSpacing: '0.05em' }}>PRESSURE <span style={{ fontSize: '0.65rem', opacity: 0.8 }}>(3PM)</span></span>
            </div>
            <div style={{ fontSize: '1.75rem', fontWeight: '800', color: '#ffffff' }}>
              {pressure}
            </div>
            <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginTop: '0.1rem' }}>
              hPa
            </div>
          </div>
          <div className="metric-accent-line" />
        </div>

        {/* Metric 4: Temperature */}
        <div className="card" style={{ padding: '1.1rem 1rem', textAlign: 'center', display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0.4rem', color: 'var(--text-secondary)', marginBottom: '0.6rem' }}>
              <Thermometer size={18} color="#38bdf8" />
              <span style={{ fontSize: '0.65rem', fontWeight: '700', letterSpacing: '0.03em' }}>TEMPERATURE <span style={{ fontSize: '0.6rem', opacity: 0.8 }}>(3PM)</span></span>
            </div>
            <div style={{ fontSize: '1.75rem', fontWeight: '800', color: '#ffffff' }}>
              {temperature}
            </div>
            <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginTop: '0.1rem' }}>
              °C
            </div>
          </div>
          <div className="metric-accent-line" />
        </div>

        {/* Metric 5: Wind Speed */}
        <div className="card" style={{ padding: '1.1rem 1rem', textAlign: 'center', display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0.4rem', color: 'var(--text-secondary)', marginBottom: '0.6rem' }}>
              <Wind size={18} color="#38bdf8" />
              <span style={{ fontSize: '0.7rem', fontWeight: '700', letterSpacing: '0.05em' }}>WIND SPEED</span>
            </div>
            <div style={{ fontSize: '1.75rem', fontWeight: '800', color: '#ffffff' }}>
              {windSpeed}
            </div>
            <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginTop: '0.1rem' }}>
              km/h
            </div>
          </div>
          <div className="metric-accent-line" />
        </div>

        {/* Metric 6: Wind Gust */}
        <div className="card" style={{ padding: '1.1rem 1rem', textAlign: 'center', display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0.4rem', color: 'var(--text-secondary)', marginBottom: '0.6rem' }}>
              <Wind size={18} color="#38bdf8" />
              <span style={{ fontSize: '0.7rem', fontWeight: '700', letterSpacing: '0.05em' }}>WIND GUST</span>
            </div>
            <div style={{ fontSize: '1.75rem', fontWeight: '800', color: '#ffffff' }}>
              {windGust}
            </div>
            <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginTop: '0.1rem' }}>
              km/h
            </div>
          </div>
          <div className="metric-accent-line" />
        </div>

      </div>

      {/* BOTTOM SECTION: KEY INSIGHTS & RISK LEVEL GUIDE */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem' }}>
        
        {/* CARD 1: KEY INSIGHTS */}
        <div className="card">
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '1.25rem' }}>
            <ClipboardList size={18} color="#38bdf8" />
            <h2 style={{ fontSize: '0.8rem', fontWeight: '700', color: 'var(--text-secondary)', letterSpacing: '0.05em' }}>
              KEY INSIGHTS
            </h2>
          </div>

          <ul style={{ listStyleType: 'disc', paddingLeft: '1.2rem', color: 'var(--text-primary)', fontSize: '0.88rem', lineHeight: '1.75' }}>
            {insights.map((item, idx) => (
              <li key={idx} style={{ marginBottom: '0.4rem' }}>
                {item}
              </li>
            ))}
          </ul>
        </div>

        {/* CARD 2: RISK LEVEL GUIDE */}
        <div className="card">
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '2.5rem' }}>
            <Info size={18} color="#38bdf8" />
            <h2 style={{ fontSize: '0.8rem', fontWeight: '700', color: 'var(--text-secondary)', letterSpacing: '0.05em' }}>
              RISK LEVEL GUIDE
            </h2>
          </div>

          {/* Stepper / Timeline Scale */}
          <div style={{ position: 'relative', width: '90%', margin: '0 auto 1rem auto' }}>
            {/* Connecting Track Line */}
            <div style={{
              position: 'absolute',
              top: '8px',
              left: '10px',
              right: '10px',
              height: '3px',
              backgroundColor: '#1e293b',
              zIndex: 1
            }} />

            {/* 4 Indicators */}
            <div style={{
              display: 'flex',
              justify: 'space-between',
              position: 'relative',
              zIndex: 2
            }}>
              
              {/* Node 1: Low Risk */}
              <div style={{ textAlign: 'center', display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
                <div style={{
                  width: '18px',
                  height: '18px',
                  borderRadius: '50%',
                  backgroundColor: '#22c55e',
                  border: score <= 30 ? '3px solid #ffffff' : '3px solid #131b2e',
                  boxShadow: score <= 30 ? '0 0 12px #22c55e' : 'none',
                  transition: 'all 0.3s ease'
                }} />
                <span style={{ fontSize: '0.8rem', fontWeight: '700', marginTop: '1rem', color: 'var(--text-primary)' }}>
                  0 - 30
                </span>
                <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginTop: '0.2rem' }}>
                  Low Risk
                </span>
              </div>

              {/* Node 2: Moderate Risk */}
              <div style={{ textAlign: 'center', display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
                <div style={{
                  width: '18px',
                  height: '18px',
                  borderRadius: '50%',
                  backgroundColor: '#eab308',
                  border: (score > 30 && score <= 60) ? '3px solid #ffffff' : '3px solid #131b2e',
                  boxShadow: (score > 30 && score <= 60) ? '0 0 12px #eab308' : 'none',
                  transition: 'all 0.3s ease'
                }} />
                <span style={{ fontSize: '0.8rem', fontWeight: '700', marginTop: '1rem', color: 'var(--text-primary)' }}>
                  31 - 60
                </span>
                <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginTop: '0.2rem' }}>
                  Moderate Risk
                </span>
              </div>

              {/* Node 3: High Risk */}
              <div style={{ textAlign: 'center', display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
                <div style={{
                  width: '18px',
                  height: '18px',
                  borderRadius: '50%',
                  backgroundColor: '#f97316',
                  border: (score > 60 && score <= 80) ? '3px solid #ffffff' : '3px solid #131b2e',
                  boxShadow: (score > 60 && score <= 80) ? '0 0 12px #f97316' : 'none',
                  transition: 'all 0.3s ease'
                }} />
                <span style={{ fontSize: '0.8rem', fontWeight: '700', marginTop: '1rem', color: 'var(--text-primary)' }}>
                  61 - 80
                </span>
                <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginTop: '0.2rem' }}>
                  High Risk
                </span>
              </div>

              {/* Node 4: Very High Risk */}
              <div style={{ textAlign: 'center', display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
                <div style={{
                  width: '18px',
                  height: '18px',
                  borderRadius: '50%',
                  backgroundColor: '#ef4444',
                  border: score > 80 ? '3px solid #ffffff' : '3px solid #131b2e',
                  boxShadow: score > 80 ? '0 0 12px #ef4444' : 'none',
                  transition: 'all 0.3s ease'
                }} />
                <span style={{ fontSize: '0.8rem', fontWeight: '700', marginTop: '1rem', color: 'var(--text-primary)' }}>
                  81 - 100
                </span>
                <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginTop: '0.2rem' }}>
                  Very High Risk
                </span>
              </div>

            </div>
          </div>

        </div>

      </div>

    </div>
  )
}
