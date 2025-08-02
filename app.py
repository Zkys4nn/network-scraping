from flask import Flask, render_template, send_file, redirect, url_for, flash, request, g, send_from_directory, abort, jsonify
from controller.orbit import orbit_scraper
from controller.netmonk_scrape import netmonk_scrape
from controller.netmonk_ss import netmonk_ss
from controller.cacti import cacti_scraper
from controller.delete_cache import controller

import os
import logging
from logging import StreamHandler, FileHandler, Formatter
from dotenv import load_dotenv
from colorama import Fore, Style, init
import time
import sys

init(autoreset=True)

class ColorFormatter(Formatter):
    def format(self, record):
        level_color = {
            'DEBUG': Fore.CYAN,
            'INFO': Fore.GREEN,
            'WARNING': Fore.YELLOW,
            'ERROR': Fore.RED,
            'CRITICAL': Fore.RED + Style.BRIGHT
        }.get(record.levelname, '')

        reset = Style.RESET_ALL
        log_fmt = f"{level_color}[%(asctime)s] [%(levelname)s] [%(name)s:%(lineno)d]: %(message)s{reset}"
        formatter = Formatter(log_fmt, "%Y-%m-%d %H:%M:%S")
        return formatter.format(record)

logger = logging.getLogger()
logger.setLevel(logging.DEBUG)

file_handler = FileHandler("app.log", encoding='utf-8')
file_handler.setLevel(logging.INFO)
file_handler.setFormatter(Formatter("[%(asctime)s] [%(levelname)s] %(message)s", "%Y-%m-%d %H:%M:%S"))

console_handler = StreamHandler(sys.stdout)
console_handler.setLevel(logging.DEBUG)
console_handler.setFormatter(ColorFormatter())

if logger.hasHandlers():
    logger.handlers.clear()
logger.addHandler(file_handler)
logger.addHandler(console_handler)

load_dotenv()
app = Flask(__name__)

@app.before_request
def log_request_info():
    g.start_time = time.time()
    app.logger.info(f"REQUEST => {request.method} {request.path} | IP: {request.remote_addr} | Params: {dict(request.args) if request.method == 'GET' else dict(request.form)}")

@app.after_request
def log_response_info(response):
    duration = time.time() - g.start_time
    app.logger.info(f"RESPONSE => {request.method} {request.path} | Status: {response.status_code} | Duration: {duration:.3f}s")
    return response

app.secret_key = os.getenv('app_key')

@app.route('/')
def index():
    app.logger.info("Akses ke halaman utama")
    return render_template('index.html')

@app.route('/orbit-scrape')
def scrape_orbit():
    controller()
    app.logger.info('Permintaan scraping Orbit diterima')
    try:
        file_path = orbit_scraper()
        if file_path and os.path.exists(file_path):
            flash("Scraping sukses! File berhasil dibuat", "success")
            app.logger.info(f"Berhasil mendapatkan data Orbit: {file_path}")
            return send_file(file_path, as_attachment=True)
        else:
            flash("File hasil scraping tidak ditemukan", "danger")
            app.logger.error("File Orbit tidak ditemukan")
            return redirect(url_for('index'))
    except Exception as e:
        app.logger.error(f"Terjadi error saat scraping Orbit: {e}")
        flash("Terjadi error saat scraping", "danger")
        return redirect(url_for('index'))

@app.route('/netmonk-scrape', methods=["POST"])
def scrape_netmonk():
    controller()
    app.logger.info('Permintaan scraping Netmonk diterima')
    try:
        start_date = request.form.get("start_date")
        end_date = request.form.get("end_date")
        auth = request.form.get("auth")
        profile = request.form.get("profile")

        file_path = netmonk_scrape(start_date, end_date, auth, profile)

        if file_path and os.path.exists(file_path):
            flash("Scraping sukses! File berhasil dibuat", "success")
            app.logger.info(f"Berhasil mendapatkan data Netmonk: {file_path}")
            return send_file(file_path, as_attachment=True)
        else:
            flash("File hasil scraping tidak ditemukan", "danger")
            app.logger.error("File Netmonk tidak ditemukan")
            return redirect(url_for('index'))
    except Exception as e:
        app.logger.error(f"Terjadi error saat scraping Netmonk: {e}")
        flash(f"Terjadi error saat scraping: {e}", "danger")
        return redirect(url_for('index'))

@app.route('/netmonk-ss', methods=["POST"])
def ss_netmonk():
    controller()
    app.logger.info("Permintaan screenshot Netmonk diterima")
    try:
        start_date = request.form.get("start_date")
        end_date = request.form.get("end_date")
        auth = request.form.get("auth")
        profile = request.form.get("profile")

        file_path = netmonk_ss(start_date, end_date, auth, profile)

        if file_path and os.path.exists(file_path):
            flash("Scraping sukses! File berhasil dibuat", "success")
            time.sleep(3)
            app.logger.info(f"Berhasil mengambil screenshot Netmonk: {file_path}")
            return send_file(file_path, as_attachment=True)
        else:
            flash("Gagal membuat file hasil scraping", "danger")
            app.logger.error("File screenshot Netmonk tidak ditemukan")
            return redirect(url_for('index'))
    except Exception as e:
        app.logger.error(f"Terjadi error saat mengambil screenshot Netmonk: {e}")
        flash(f"Terjadi error saat scraping: {e}", "danger")
        return redirect(url_for('index'))

@app.route('/cacti', methods=["POST"])
def scrape_cacti():
    controller()
    app.logger.info("Permintaan scraping Cacti diterima")
    try:
        start_date = request.form.get("start_date")
        end_date = request.form.get("end_date")

        file_path = cacti_scraper(start_date, end_date)

        if file_path and os.path.exists(file_path):
            flash("Scraping sukses! File berhasil dibuat", "success")
            app.logger.info(f"Berhasil mendapatkan data Cacti: {file_path}")
            return send_file(file_path, as_attachment=True)
        else:
            flash("File hasil scraping tidak ditemukan", "danger")
            app.logger.error("File Cacti tidak ditemukan")
            return redirect(url_for('index'))
    except Exception as e:
        app.logger.error(f"Terjadi error saat scraping Cacti: {e}")
        flash(f"Terjadi error saat scraping: {e}", "danger")
        return redirect(url_for('index'))

@app.route('/insert')
def insert():
    return render_template('insert.html')

@app.route('/insert-orbit')
def insert_orbit():
    return render_template('insert/orbit.html')

@app.route('/insert-netmonk', methods=['POST'])
def insert_netmonk():
    return render_template('insert/netmonk.html')


# @app.route('/download', methods=['POST'])
# def download():
#     return render_template('download/index.html')



BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ORBIT_FOLDER = os.path.join(BASE_DIR, 'output', 'orbit')
NETMONK_FOLDER = os.path.join(BASE_DIR, 'output', 'netmonk')
CACTI_FOLDER = os.path.join(BASE_DIR, 'output', 'cacti')

@app.route('/download', methods=['GET', 'POST'])
def download_panel():
    content = ""
    if request.method == 'POST':
        tool = request.form.get('tool')
        print("POST tool:", tool)
        if tool in ['orbit', 'netmonk', 'cacti']:
            path = os.path.join(app.root_path, 'templates', 'download', tool, 'index.html')
            print("Reading file:", path)
            if os.path.exists(path):
                with open(path, 'r', encoding='utf-8') as f:
                    content = f.read()
                print("Content loaded, length:", len(content))
            else:
                print("File not found:", path)
                content = f"<p>File {tool} tidak ditemukan.</p>"
        else:
            print("Tool tidak valid:", tool)
            content = "<p>Tool tidak valid.</p>"
    else:
        print("GET request to /download")

    return render_template('download/index.html', content=content)

@app.route('/api/files/orbit')
def api_list_orbit_files():
    try:
        files = os.listdir(ORBIT_FOLDER)
        files = [f for f in files if os.path.isfile(os.path.join(ORBIT_FOLDER, f))]
        return jsonify(files)
    except FileNotFoundError:
        abort(404, description="Folder orbit tidak ditemukan.")

@app.route('/api/files/netmonk')
def api_list_netmonk_files():
    try:
        files = os.listdir(NETMONK_FOLDER)
        files = [f for f in files if os.path.isfile(os.path.join(NETMONK_FOLDER, f))]
        return jsonify(files)
    except FileNotFoundError:
        abort(404, description="Folder netmonk tidak ditemukan.")

@app.route('/api/files/cacti')
def api_list_cacti_files():
    try:
        files = os.listdir(CACTI_FOLDER)
        files = [f for f in files if os.path.isfile(os.path.join(CACTI_FOLDER, f))]
        return jsonify(files)
    except FileNotFoundError:
        abort(404, description="Folder cacti tidak ditemukan.")


@app.route('/download/orbit/<filename>')
def download_orbit_file(filename):
    try:
        return send_from_directory(ORBIT_FOLDER, filename, as_attachment=True)
    except FileNotFoundError:
        abort(404, description="File Orbit tidak ditemukan.")

@app.route('/download/netmonk/<filename>')
def download_netmonk_file(filename):
    try:
        return send_from_directory(NETMONK_FOLDER, filename, as_attachment=True)
    except FileNotFoundError:
        abort(404, description="File Netmonk tidak ditemukan.")

@app.route('/download/cacti/<filename>')
def download_cacti_file(filename):
    try:
        return send_from_directory(CACTI_FOLDER, filename, as_attachment=True)
    except FileNotFoundError:
        abort(404, description="File Cacti tidak ditemukan.")



if __name__ == '__main__':
    os.makedirs("hasil", exist_ok=True)
    app.logger.info("Starting Flask app on http://localhost:5100")
    app.run(debug=True, port=5200, host='localhost')
