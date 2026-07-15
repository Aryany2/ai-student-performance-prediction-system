import { useState, useEffect } from 'react';
import axios from 'axios';
import { Plus, Search, Trash2 } from 'lucide-react';

const StudentManagement = () => {
  const [students, setStudents] = useState([]);
  const [search, setSearch] = useState('');
  
  const fetchStudents = async () => {
    try {
      const token = localStorage.getItem('token');
      const res = await axios.get('http://127.0.0.1:8000/students', {
        headers: { Authorization: `Bearer ${token}` }
      });
      setStudents(res.data);
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    fetchStudents();
  }, []);

  const handleDelete = async (id) => {
    if(window.confirm('Are you sure you want to delete this student?')) {
      try {
        const token = localStorage.getItem('token');
        await axios.delete(`http://127.0.0.1:8000/students/${id}`, {
          headers: { Authorization: `Bearer ${token}` }
        });
        fetchStudents();
      } catch (err) {
        alert('Not authorized or error occurred');
      }
    }
  };

  const [showModal, setShowModal] = useState(false);
  const [newStudent, setNewStudent] = useState({
    student_id: '',
    name: '',
    attendance_percentage: '',
    final_exam_marks: ''
  });

  const handleAddSubmit = async (e) => {
    e.preventDefault();
    try {
      const token = localStorage.getItem('token');
      await axios.post('http://127.0.0.1:8000/students', newStudent, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setShowModal(false);
      setNewStudent({ student_id: '', name: '', attendance_percentage: '', final_exam_marks: '' });
      fetchStudents();
    } catch (err) {
      alert('Failed to add student. Ensure all fields are valid.');
    }
  };

  const filteredStudents = students.filter(s => s.name.toLowerCase().includes(search.toLowerCase()) || s.student_id.includes(search));

  return (
    <div className="space-y-6 relative">
      <div className="flex justify-between items-center">
        <h1 className="text-2xl font-bold text-gray-800">Student Management</h1>
        <button onClick={() => setShowModal(true)} className="bg-primary-600 text-white px-4 py-2 rounded-xl flex items-center space-x-2 hover:bg-primary-700 transition-colors shadow-sm">
          <Plus size={20} />
          <span>Add Student</span>
        </button>
      </div>

      {showModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white p-6 rounded-2xl shadow-xl w-96">
            <h2 className="text-xl font-bold mb-4">Add New Student</h2>
            <form onSubmit={handleAddSubmit} className="space-y-4">
              <div>
                <label className="block text-sm font-medium mb-1">Student ID</label>
                <input required type="text" className="w-full border p-2 rounded-lg" value={newStudent.student_id} onChange={e => setNewStudent({...newStudent, student_id: e.target.value})} />
              </div>
              <div>
                <label className="block text-sm font-medium mb-1">Name</label>
                <input required type="text" className="w-full border p-2 rounded-lg" value={newStudent.name} onChange={e => setNewStudent({...newStudent, name: e.target.value})} />
              </div>
              <div>
                <label className="block text-sm font-medium mb-1">Attendance (%)</label>
                <input required type="number" className="w-full border p-2 rounded-lg" value={newStudent.attendance_percentage} onChange={e => setNewStudent({...newStudent, attendance_percentage: e.target.value})} />
              </div>
              <div>
                <label className="block text-sm font-medium mb-1">Final Exam Marks</label>
                <input required type="number" className="w-full border p-2 rounded-lg" value={newStudent.final_exam_marks} onChange={e => setNewStudent({...newStudent, final_exam_marks: e.target.value})} />
              </div>
              <div className="flex justify-end space-x-2 mt-4">
                <button type="button" onClick={() => setShowModal(false)} className="px-4 py-2 text-gray-600 border rounded-lg">Cancel</button>
                <button type="submit" className="px-4 py-2 bg-primary-600 text-white rounded-lg">Save</button>
              </div>
            </form>
          </div>
        </div>
      )}

      <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100">
        <div className="flex items-center bg-gray-50 border border-gray-200 rounded-xl px-4 py-2 mb-6 w-80">
          <Search size={20} className="text-gray-400" />
          <input 
            type="text" 
            placeholder="Search students..." 
            className="bg-transparent border-none focus:outline-none ml-2 w-full text-sm"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="border-b border-gray-200 text-sm text-gray-500">
                <th className="py-3 font-medium">ID</th>
                <th className="py-3 font-medium">Name</th>
                <th className="py-3 font-medium">Attendance</th>
                <th className="py-3 font-medium">Marks</th>
                <th className="py-3 font-medium">Performance</th>
                <th className="py-3 font-medium text-right">Actions</th>
              </tr>
            </thead>
            <tbody>
              {filteredStudents.map((s) => (
                <tr key={s.id} className="border-b border-gray-100 hover:bg-gray-50 transition-colors">
                  <td className="py-4 text-sm font-medium text-gray-800">{s.student_id}</td>
                  <td className="py-4 text-sm text-gray-600">{s.name}</td>
                  <td className="py-4 text-sm text-gray-600">{s.attendance_percentage}%</td>
                  <td className="py-4 text-sm text-gray-600">{s.final_exam_marks}</td>
                  <td className="py-4 text-sm">
                    <span className={`px-3 py-1 rounded-full text-xs font-medium ${
                      s.performance_category === 'Excellent' ? 'bg-green-100 text-green-700' :
                      s.performance_category === 'Average' ? 'bg-blue-100 text-blue-700' :
                      s.performance_category === 'Pass' ? 'bg-orange-100 text-orange-700' :
                      'bg-red-100 text-red-700'
                    }`}>
                      {s.performance_category || 'N/A'}
                    </span>
                  </td>
                  <td className="py-4 text-sm text-right flex justify-end space-x-2">
                    <button onClick={() => handleDelete(s.id)} className="text-red-500 hover:bg-red-50 p-2 rounded-lg transition-colors">
                      <Trash2 size={18} />
                    </button>
                  </td>
                </tr>
              ))}
              {filteredStudents.length === 0 && (
                <tr>
                  <td colSpan="6" className="py-8 text-center text-gray-500">No students found</td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default StudentManagement;
