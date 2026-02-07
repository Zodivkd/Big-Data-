import React, { useState, useEffect } from 'react';
import { BarChart, Bar, LineChart, Line, PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { Bus, Clock, AlertTriangle, TrendingUp, MapPin, Activity } from 'lucide-react';

const NepalBusDashboard = () => {
  const [activeTab, setActiveTab] = useState('overview');
  const [selectedRoute, setSelectedRoute] = useState('all');

  // Simulated data based on Nepal bus analytics
  const delayData = [
    { category: 'On Time', count: 2450, color: '#10b981' },
    { category: 'Minor Delay', count: 1820, color: '#f59e0b' },
    { category: 'Moderate Delay', count: 1230, color: '#ef4444' },
    { category: 'Major Delay', count: 500, color: '#991b1b' }
  ];

  const hourlyData = [
    { hour: '6:00', delay: 5 }, { hour: '7:00', delay: 8 }, { hour: '8:00', delay: 18 },
    { hour: '9:00', delay: 22 }, { hour: '10:00', delay: 19 }, { hour: '11:00', delay: 12 },
    { hour: '12:00', delay: 10 }, { hour: '13:00', delay: 9 }, { hour: '14:00', delay: 11 },
    { hour: '15:00', delay: 14 }, { hour: '16:00', delay: 16 }, { hour: '17:00', delay: 25 },
    { hour: '18:00', delay: 28 }, { hour: '19:00', delay: 23 }, { hour: '20:00', delay: 15 }
  ];

  const routePerformance = [
    { route: 'Ratna Park - Kalanki', avgDelay: 22.5, trips: 450 },
    { route: 'Old Buspark - Koteshwor', avgDelay: 18.3, trips: 520 },
    { route: 'Lagankhel - Swayambhu', avgDelay: 15.7, trips: 380 },
    { route: 'Chabahil - Balaju', avgDelay: 19.2, trips: 410 },
    { route: 'Baneswor - Bhaktapur', avgDelay: 25.8, trips: 340 }
  ];

  const weatherImpact = [
    { weather: 'Clear', delay: 12.5 },
    { weather: 'Fog', delay: 16.8 },
    { weather: 'Rain', delay: 21.3 }
  ];

  const disruptionTypes = [
    { type: 'Traffic Jam', count: 450, impact: 18.5 },
    { type: 'Road Construction', count: 280, impact: 25.3 },
    { type: 'Festival/Event', count: 220, impact: 15.2 },
    { type: 'Accident', count: 180, impact: 32.7 },
    { type: 'Vehicle Breakdown', count: 150, impact: 28.4 },
    { type: 'Strike/Bandh', count: 120, impact: 45.6 }
  ];

  const liveMetrics = {
    totalBuses: 248,
    activeBuses: 187,
    avgDelay: 16.4,
    onTimePerf: 72.3,
    totalRoutes: 8,
    activeDisruptions: 12
  };

  const StatCard = ({ icon: Icon, title, value, unit, trend, color }) => (
    <div className="bg-white rounded-lg shadow-md p-6 border-l-4" style={{ borderLeftColor: color }}>
      <div className="flex items-center justify-between">
        <div>
          <p className="text-gray-600 text-sm font-medium">{title}</p>
          <p className="text-3xl font-bold mt-2" style={{ color }}>
            {value}{unit}
          </p>
          {trend && (
            <p className="text-sm text-gray-500 mt-1">{trend}</p>
          )}
        </div>
        <Icon className="w-12 h-12 opacity-20" style={{ color }} />
      </div>
    </div>
  );

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-gradient-to-r from-blue-600 to-blue-800 text-white shadow-lg">
        <div className="max-w-7xl mx-auto px-6 py-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <Bus className="w-10 h-10" />
              <div>
                <h1 className="text-3xl font-bold">Nepal Bus Analytics</h1>
                <p className="text-blue-100 text-sm">Real-time Transport Predictive System</p>
              </div>
            </div>
            <div className="text-right">
              <p className="text-sm text-blue-100">Last Updated</p>
              <p className="font-semibold">{new Date().toLocaleString()}</p>
            </div>
          </div>
        </div>
      </div>

      {/* Tabs */}
      <div className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-6">
          <div className="flex gap-1">
            {['overview', 'routes', 'disruptions', 'predictions'].map(tab => (
              <button
                key={tab}
                onClick={() => setActiveTab(tab)}
                className={`px-6 py-3 font-medium capitalize transition-colors ${
                  activeTab === tab
                    ? 'border-b-2 border-blue-600 text-blue-600'
                    : 'text-gray-600 hover:text-gray-900'
                }`}
              >
                {tab}
              </button>
            ))}
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-6 py-8">
        {/* Overview Tab */}
        {activeTab === 'overview' && (
          <div className="space-y-6">
            {/* Key Metrics */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
              <StatCard
                icon={Bus}
                title="Active Buses"
                value={liveMetrics.activeBuses}
                unit={`/${liveMetrics.totalBuses}`}
                color="#3b82f6"
              />
              <StatCard
                icon={Clock}
                title="Avg Delay"
                value={liveMetrics.avgDelay}
                unit=" min"
                trend="+2.3 vs yesterday"
                color="#ef4444"
              />
              <StatCard
                icon={TrendingUp}
                title="On-Time Performance"
                value={liveMetrics.onTimePerf}
                unit="%"
                trend="Above target"
                color="#10b981"
              />
              <StatCard
                icon={AlertTriangle}
                title="Active Disruptions"
                value={liveMetrics.activeDisruptions}
                unit=""
                color="#f59e0b"
              />
            </div>

            {/* Charts Row 1 */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Delay Distribution */}
              <div className="bg-white rounded-lg shadow-md p-6">
                <h3 className="text-lg font-bold text-gray-800 mb-4">Delay Distribution</h3>
                <ResponsiveContainer width="100%" height={300}>
                  <PieChart>
                    <Pie
                      data={delayData}
                      cx="50%"
                      cy="50%"
                      labelLine={false}
                      label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                      outerRadius={100}
                      fill="#8884d8"
                      dataKey="count"
                    >
                      {delayData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.color} />
                      ))}
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
              </div>

              {/* Hourly Pattern */}
              <div className="bg-white rounded-lg shadow-md p-6">
                <h3 className="text-lg font-bold text-gray-800 mb-4">Average Delay by Hour</h3>
                <ResponsiveContainer width="100%" height={300}>
                  <LineChart data={hourlyData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="hour" />
                    <YAxis label={{ value: 'Minutes', angle: -90, position: 'insideLeft' }} />
                    <Tooltip />
                    <Line type="monotone" dataKey="delay" stroke="#3b82f6" strokeWidth={3} />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* Weather Impact */}
            <div className="bg-white rounded-lg shadow-md p-6">
              <h3 className="text-lg font-bold text-gray-800 mb-4">Weather Impact on Delays</h3>
              <ResponsiveContainer width="100%" height={250}>
                <BarChart data={weatherImpact}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="weather" />
                  <YAxis label={{ value: 'Avg Delay (min)', angle: -90, position: 'insideLeft' }} />
                  <Tooltip />
                  <Bar dataKey="delay" fill="#10b981" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        )}

        {/* Routes Tab */}
        {activeTab === 'routes' && (
          <div className="space-y-6">
            <div className="bg-white rounded-lg shadow-md p-6">
              <h3 className="text-lg font-bold text-gray-800 mb-4">Route Performance Analysis</h3>
              <ResponsiveContainer width="100%" height={400}>
                <BarChart data={routePerformance} layout="vertical">
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis type="number" label={{ value: 'Average Delay (minutes)', position: 'bottom' }} />
                  <YAxis dataKey="route" type="category" width={200} />
                  <Tooltip />
                  <Bar dataKey="avgDelay" fill="#ef4444" />
                </BarChart>
              </ResponsiveContainer>
            </div>

            <div className="bg-white rounded-lg shadow-md p-6">
              <h3 className="text-lg font-bold text-gray-800 mb-4">Route Details</h3>
              <div className="overflow-x-auto">
                <table className="min-w-full divide-y divide-gray-200">
                  <thead className="bg-gray-50">
                    <tr>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Route</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Avg Delay</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Total Trips</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
                    </tr>
                  </thead>
                  <tbody className="bg-white divide-y divide-gray-200">
                    {routePerformance.map((route, idx) => (
                      <tr key={idx} className="hover:bg-gray-50">
                        <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">{route.route}</td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{route.avgDelay} min</td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{route.trips}</td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <span className={`px-2 py-1 text-xs font-semibold rounded-full ${
                            route.avgDelay < 15 ? 'bg-green-100 text-green-800' :
                            route.avgDelay < 20 ? 'bg-yellow-100 text-yellow-800' :
                            'bg-red-100 text-red-800'
                          }`}>
                            {route.avgDelay < 15 ? 'Good' : route.avgDelay < 20 ? 'Fair' : 'Poor'}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        )}

        {/* Disruptions Tab */}
        {activeTab === 'disruptions' && (
          <div className="space-y-6">
            <div className="bg-white rounded-lg shadow-md p-6">
              <h3 className="text-lg font-bold text-gray-800 mb-4">Disruption Types & Impact</h3>
              <ResponsiveContainer width="100%" height={400}>
                <BarChart data={disruptionTypes}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="type" angle={-20} textAnchor="end" height={100} />
                  <YAxis yAxisId="left" label={{ value: 'Count', angle: -90, position: 'insideLeft' }} />
                  <YAxis yAxisId="right" orientation="right" label={{ value: 'Impact (min)', angle: 90, position: 'insideRight' }} />
                  <Tooltip />
                  <Legend />
                  <Bar yAxisId="left" dataKey="count" fill="#3b82f6" name="Frequency" />
                  <Bar yAxisId="right" dataKey="impact" fill="#ef4444" name="Avg Delay Impact" />
                </BarChart>
              </ResponsiveContainer>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              {disruptionTypes.slice(0, 3).map((disruption, idx) => (
                <div key={idx} className="bg-white rounded-lg shadow-md p-6 border-t-4 border-red-500">
                  <div className="flex items-center gap-3 mb-3">
                    <AlertTriangle className="w-6 h-6 text-red-500" />
                    <h4 className="font-bold text-gray-800">{disruption.type}</h4>
                  </div>
                  <div className="space-y-2">
                    <div className="flex justify-between">
                      <span className="text-gray-600">Occurrences:</span>
                      <span className="font-semibold">{disruption.count}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Avg Impact:</span>
                      <span className="font-semibold text-red-600">{disruption.impact} min</span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Predictions Tab */}
        {activeTab === 'predictions' && (
          <div className="space-y-6">
            <div className="bg-gradient-to-r from-purple-500 to-purple-700 rounded-lg shadow-md p-6 text-white">
              <h3 className="text-2xl font-bold mb-2">AI-Powered Delay Predictions</h3>
              <p className="text-purple-100">Using Random Forest & Gradient Boosting models trained on 6,000+ historical records</p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="bg-white rounded-lg shadow-md p-6">
                <h4 className="font-bold text-gray-800 mb-4 flex items-center gap-2">
                  <Activity className="w-5 h-5 text-blue-600" />
                  Classification Model
                </h4>
                <div className="space-y-3">
                  <div className="flex justify-between items-center">
                    <span className="text-gray-600">Model Type:</span>
                    <span className="font-semibold">Random Forest</span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-gray-600">Accuracy:</span>
                    <span className="font-semibold text-green-600">87.3%</span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-gray-600">Classes:</span>
                    <span className="font-semibold">4 Categories</span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-gray-600">Features:</span>
                    <span className="font-semibold">7 Variables</span>
                  </div>
                </div>
              </div>

              <div className="bg-white rounded-lg shadow-md p-6">
                <h4 className="font-bold text-gray-800 mb-4 flex items-center gap-2">
                  <TrendingUp className="w-5 h-5 text-green-600" />
                  Regression Model
                </h4>
                <div className="space-y-3">
                  <div className="flex justify-between items-center">
                    <span className="text-gray-600">Model Type:</span>
                    <span className="font-semibold">Gradient Boosting</span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-gray-600">MAE:</span>
                    <span className="font-semibold text-blue-600">4.2 minutes</span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-gray-600">R² Score:</span>
                    <span className="font-semibold text-green-600">0.83</span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-gray-600">CV Score:</span>
                    <span className="font-semibold">0.85 ± 0.03</span>
                  </div>
                </div>
              </div>
            </div>

            <div className="bg-white rounded-lg shadow-md p-6">
              <h4 className="font-bold text-gray-800 mb-4">Top Predictive Features</h4>
              <div className="space-y-3">
                {[
                  { feature: 'Is Peak Hour', importance: 0.28 },
                  { feature: 'Weather Condition', importance: 0.22 },
                  { feature: 'Traffic Density', importance: 0.19 },
                  { feature: 'Distance (km)', importance: 0.15 },
                  { feature: 'Scheduled Hour', importance: 0.16 }
                ].map((item, idx) => (
                  <div key={idx}>
                    <div className="flex justify-between mb-1">
                      <span className="text-sm font-medium text-gray-700">{item.feature}</span>
                      <span className="text-sm font-semibold text-gray-900">{(item.importance * 100).toFixed(0)}%</span>
                    </div>
                    <div className="w-full bg-gray-200 rounded-full h-2">
                      <div
                        className="bg-blue-600 h-2 rounded-full"
                        style={{ width: `${item.importance * 100}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div className="bg-amber-50 border-l-4 border-amber-500 p-6 rounded">
              <div className="flex items-start gap-3">
                <AlertTriangle className="w-6 h-6 text-amber-600 flex-shrink-0 mt-1" />
                <div>
                  <h4 className="font-bold text-amber-900 mb-2">Peak Hour Prediction</h4>
                  <p className="text-amber-800 text-sm">
                    Model predicts <strong>high delays (20+ minutes)</strong> expected during:
                    <strong> 8-10 AM</strong> and <strong>5-7 PM</strong> today. 
                    Weather forecast shows possible rain which may increase delays by an additional 8-12 minutes.
                  </p>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Footer */}
      <div className="bg-gray-800 text-white py-6 mt-12">
        <div className="max-w-7xl mx-auto px-6 text-center">
          <p className="text-sm">Nepal Bus Transport Analytics | Big Data Programming Project</p>
          <p className="text-xs text-gray-400 mt-1">Student ID: 240192 | Supervisor: Mr. Siddhartha Neupane</p>
        </div>
      </div>
    </div>
  );
};

export default NepalBusDashboard;