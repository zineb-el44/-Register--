from flask import Flask, render_template, request
import mysql.connector

app = Flask(__name__)


def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="12345678",
        database="uni_reservation"
    )

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/reserve', methods=['POST'])
def reserve():
    if request.method == 'POST':

        name = request.form['full_name']
        room_id = request.form['room_id']
        date = request.form['res_date']
        start = request.form['start_time']
        end = request.form['end_time']
        
        start_time = f"{date} {start}:00"
        end_time = f"{date} {end}:00"

        try:
            db = get_db()
            cursor = db.cursor()

            check_query = """
                SELECT * FROM reservations 
                WHERE room_id = %s 
                AND status = 'active'
                AND (start_time < %s AND end_time > %s)
            """
        
            cursor.execute(check_query, (room_id, end_time, start_time))
            conflict = cursor.fetchone() 

            if conflict:
                return render_template('index.html', error="❌ Error: This hall is already booked at this time!")

            sql = "INSERT INTO reservations (username, room_id, start_time, end_time, status) VALUES (%s, %s, %s, %s, 'active')"
            cursor.execute(sql, (name, room_id, start_time, end_time))
            db.commit() 
            
            cursor.close()
            db.close()
            
            return render_template('index.html', success="✅ Reservation Confirmed and saved in Database!")
            
        except Exception as e:
            return f"<h3 style='color:red; text-align:center;'>Database Error: {e}</h3>"

if __name__ == '__main__':
    app.run(debug=True, port=8080)