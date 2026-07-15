import axios from 'axios';

async function test() {
  try {
    const formData = new URLSearchParams();
    formData.append('username', 'admin');
    formData.append('password', 'admin123');

    const response = await axios.post('http://127.0.0.1:8000/login', formData, {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
    });
    console.log("Success:", response.data);
  } catch (err) {
    console.error("Error:", err.response ? err.response.data : err.message);
  }
}

test();
