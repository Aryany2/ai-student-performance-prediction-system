import { useState } from 'react';
import axios from 'axios';
import { BrainCircuit, Loader2, AlertCircle, CheckCircle, TrendingUp, Download, Mail } from 'lucide-react';
import html2pdf from 'html2pdf.js';

const PredictionPage = () => {
  const [formData, setFormData] = useState({
    student_id: 'PRED001',
    name: 'New Student',
    age: 20,
    gender: 'Male',
    attendance_percentage: 75,
    study_hours_per_day: 3,
    previous_semester_marks: 60,
    assignment_score: 70,
    quiz_score: 65,
    midterm_marks: 68,
    final_exam_marks: 72,
    participation_score: 80,
    internet_access: true,
    parental_education: 'Bachelor',
    family_income: 'Medium',
    sleep_hours: 6,
    extra_curricular_activities: true
  });
  
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);

  const handleChange = (e) => {
    const value = e.target.type === 'checkbox' ? e.target.checked : e.target.value;
    setFormData({...formData, [e.target.name]: value});
  };

  const handlePredict = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const token = localStorage.getItem('token');
      const res = await axios.post('http://127.0.0.1:8000/predict', formData, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setResult(res.data);
    } catch (err) {
      console.error(err);
      alert('Prediction failed. Is the model loaded on the backend?');
    } finally {
      setLoading(false);
    }
  };

  const handleDownloadPDF = () => {
    const element = document.getElementById('prediction-result-card');
    const opt = {
      margin:       1,
      filename:     `${formData.name}_Prediction_Report.pdf`,
      image:        { type: 'jpeg', quality: 0.98 },
      html2canvas:  { scale: 2 },
      jsPDF:        { unit: 'in', format: 'letter', orientation: 'portrait' }
    };
    html2pdf().set(opt).from(element).save();
  };

  const handleEmailReport = async () => {
    try {
      const token = localStorage.getItem('token');
      const emailHtml = `Student: ${formData.name}\nPrediction: ${result.prediction}\nConfidence: ${result.confidence_score.toFixed(1)}%\nSuggestions: ${result.suggestions.join(', ')}`;
      
      await axios.post('http://127.0.0.1:8000/send-email', {
        email: 'teacher@aipredictor.com',
        subject: `Performance Report: ${formData.name}`,
        body: emailHtml
      }, {
        headers: { Authorization: `Bearer ${token}` }
      });
      alert('Email sent successfully!');
    } catch (err) {
      alert('Failed to send email');
    }
  };

  return (
    <div className="flex flex-col lg:flex-row gap-8">
      <div className="flex-1 bg-white p-8 rounded-2xl shadow-sm border border-gray-100">
        <div className="flex items-center space-x-3 mb-6">
          <div className="bg-primary-100 p-2 rounded-lg text-primary-600">
            <BrainCircuit size={24} />
          </div>
          <h1 className="text-2xl font-bold text-gray-800">AI Performance Predictor</h1>
        </div>

        <form onSubmit={handlePredict} className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* A few key inputs for demonstration */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Attendance (%)</label>
            <input type="number" name="attendance_percentage" value={formData.attendance_percentage} onChange={handleChange} className="w-full px-4 py-2 border border-gray-200 rounded-xl focus:ring-2 focus:ring-primary-500 outline-none" required />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Study Hours / Day</label>
            <input type="number" name="study_hours_per_day" value={formData.study_hours_per_day} onChange={handleChange} className="w-full px-4 py-2 border border-gray-200 rounded-xl focus:ring-2 focus:ring-primary-500 outline-none" required />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Previous Marks</label>
            <input type="number" name="previous_semester_marks" value={formData.previous_semester_marks} onChange={handleChange} className="w-full px-4 py-2 border border-gray-200 rounded-xl focus:ring-2 focus:ring-primary-500 outline-none" required />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Final Exam Marks</label>
            <input type="number" name="final_exam_marks" value={formData.final_exam_marks} onChange={handleChange} className="w-full px-4 py-2 border border-gray-200 rounded-xl focus:ring-2 focus:ring-primary-500 outline-none" required />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Sleep Hours</label>
            <input type="number" name="sleep_hours" value={formData.sleep_hours} onChange={handleChange} className="w-full px-4 py-2 border border-gray-200 rounded-xl focus:ring-2 focus:ring-primary-500 outline-none" required />
          </div>
          <div className="flex items-center space-x-3 pt-6">
            <input type="checkbox" name="extra_curricular_activities" checked={formData.extra_curricular_activities} onChange={handleChange} className="w-5 h-5 text-primary-600 rounded" />
            <label className="text-sm font-medium text-gray-700">Extra Curricular Activities</label>
          </div>

          <div className="col-span-1 md:col-span-2 pt-4">
            <button disabled={loading} className="w-full bg-primary-600 hover:bg-primary-700 text-white py-3 rounded-xl font-semibold shadow-lg shadow-primary-500/30 transition-all flex justify-center items-center space-x-2">
              {loading ? <Loader2 className="animate-spin" size={20} /> : <BrainCircuit size={20} />}
              <span>{loading ? 'Analyzing Data...' : 'Run Prediction'}</span>
            </button>
          </div>
        </form>
      </div>

      <div className="w-full lg:w-96 space-y-6">
        {result ? (
          <div className="space-y-4">
            <div id="prediction-result-card" className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100 animate-fade-in-up">
              <h2 className="text-lg font-bold text-gray-800 mb-4">Prediction Results</h2>
              
              <div className="mb-6">
                <p className="text-sm text-gray-500 mb-1">Predicted Category</p>
                <div className={`text-2xl font-bold flex items-center space-x-2 ${
                  result.prediction === 'Fail' ? 'text-red-600' :
                  result.prediction === 'Average' ? 'text-blue-600' :
                  'text-green-600'
                }`}>
                  {result.prediction === 'Fail' ? <AlertCircle /> : result.prediction === 'Excellent' ? <TrendingUp /> : <CheckCircle />}
                  <span>{result.prediction}</span>
                </div>
              </div>

              <div className="mb-6">
                <div className="flex justify-between items-end mb-2">
                  <p className="text-sm text-gray-500">Confidence Score</p>
                  <span className="font-semibold text-gray-800">{result.confidence_score.toFixed(1)}%</span>
                </div>
                <div className="w-full bg-gray-100 rounded-full h-2.5">
                  <div className="bg-primary-600 h-2.5 rounded-full transition-all duration-1000" style={{ width: `${result.confidence_score}%` }}></div>
                </div>
              </div>

              <div>
                <p className="text-sm text-gray-500 mb-3">AI Suggestions</p>
                <ul className="space-y-2">
                  {result.suggestions.map((s, i) => (
                    <li key={i} className="flex items-start space-x-2 text-sm text-gray-700 bg-gray-50 p-3 rounded-lg border border-gray-100">
                      <span className="text-primary-500 font-bold">•</span>
                      <span>{s}</span>
                    </li>
                  ))}
                </ul>
              </div>
            </div>

            <div className="flex space-x-4">
              <button onClick={handleDownloadPDF} className="flex-1 bg-white border border-gray-200 text-gray-700 py-2 rounded-xl font-medium hover:bg-gray-50 transition-colors flex items-center justify-center space-x-2 shadow-sm">
                <Download size={18} />
                <span>Export PDF</span>
              </button>
              <button onClick={handleEmailReport} className="flex-1 bg-white border border-gray-200 text-gray-700 py-2 rounded-xl font-medium hover:bg-gray-50 transition-colors flex items-center justify-center space-x-2 shadow-sm">
                <Mail size={18} />
                <span>Email Report</span>
              </button>
            </div>
          </div>
        ) : (
          <div className="bg-gray-50 border border-gray-200 border-dashed rounded-2xl p-8 flex flex-col items-center justify-center text-center h-full">
            <BrainCircuit size={48} className="text-gray-300 mb-4" />
            <p className="text-gray-500 font-medium">Enter student details and click Predict to see the AI analysis here.</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default PredictionPage;
