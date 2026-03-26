import pandas as pd
import pymysql
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime

# 🔹 DB CONNECTION
conn = pymysql.connect(
    host='139.84.148.46',
    user='DAuser',
    password='da@SMPL2026',
    database='luxLiveDB'
)

# 🔹 SQL QUERY (COLUMN ORDER FIXED)
query = """
SELECT 
    DATE(b.first_login_on) AS Login_Date,
    DAYNAME(b.first_login_on) AS Day,
    COUNT(b.first_login_on) AS Download_count
FROM business_users b
WHERE b.business_type_id = 4
AND DATE(b.first_login_on) >= DATE_SUB(CURDATE(), INTERVAL WEEKDAY(CURDATE()) DAY)
GROUP BY Login_Date, Day
ORDER BY Login_Date;
"""

df = pd.read_sql(query, conn)

# 🔹 TOTAL VALUE
total = df['Download_count'].sum()

# 🔹 CONVERT TO HTML (WITHOUT TOTAL FIRST)
html_table = df.to_html(index=False)

# 🎨 STYLE TABLE
html_table = html_table.replace(
    '<table border="1" class="dataframe">',
    '''
    <table border="1" style="
        border-collapse: collapse;
        width: 70%;
        text-align: center;
        font-family: Arial;
    ">
    '''
)

# 🟡 HEADER STYLE
html_table = html_table.replace(
    '<thead>',
    '<thead style="background-color: yellow; text-align: center;">'
)

# 🔹 ADD MERGED TOTAL ROW (CENTER)
total_row_html = f"""
<tr style="background-color:#f4a261; font-weight:bold; text-align:center;">
    <td colspan="2">Total</td>
    <td>{total}</td>
</tr>
"""

# Insert before closing table
html_table = html_table.replace('</tbody>', total_row_html + '</tbody>')

# 🔹 EMAIL CONFIG
from_email = "vgoud3335@gmail.com"
to_email = "jayavedhan@simpel.ai"
password = "iambbycijjbuqffo"

msg = MIMEMultipart()
msg['Subject'] = f"Lux Daily Downloaded Count Report - {datetime.now().date()}"
msg['From'] = from_email
msg['To'] = to_email

body = f"""
Hi Sir,<br><br>

Please find this Daily Lux download count report:<br><br>

{html_table}

<br><br>
Regards,<br>
Vijay
"""

msg.attach(MIMEText(body, 'html'))

# 🔹 SEND EMAIL
server = smtplib.SMTP('smtp.gmail.com', 587)
server.starttls()
server.login(from_email, password)
server.send_message(msg)
server.quit()

print("✅ Email Sent Successfully")