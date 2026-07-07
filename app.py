import sqlite3
from flask import Flask, render_template, request, redirect, session
from flask import send_file
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph
from email_utils import send_invitation_email
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
app.secret_key = "cinema_pr_secret_key"
def influencer_required():

    if 'user_id' not in session:
        return False

    return session.get('role') == "influencer"


def media_required():

    if 'user_id' not in session:
        return False

    return session.get('role') == "media"
def admin_required():

    if 'user_id' not in session:
        return False

    if session.get('role') != "admin":
        return False

    return True

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        conn = sqlite3.connect('database/cinema_pr.db')
        cursor = conn.cursor()
        cursor.execute("""
    SELECT *
    FROM users
    WHERE email = ?
    AND password = ?
    """, (email, password))

        user = cursor.fetchone()
        conn.close()
        if user:
            session['user_id'] = user[0]
            session['user_name'] = user[1]
            session['role'] = user[4]
            if user[4] == 'admin':
                return redirect('/dashboard')

            elif user[4] == 'influencer':
                return redirect('/influencer_dashboard')

            elif user[4] == 'media':
                return redirect('/media_dashboard')

        else:
            return "Invalid Email or Password"

    return render_template('login.html')
def log_activity(activity):

    conn = sqlite3.connect("database/cinema_pr.db")

    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO activity_log
        (username, role, activity)

        VALUES (?, ?, ?)
    """,
    (
        session.get("user_name"),
        session.get("role"),
        activity
    ))

    conn.commit()

    conn.close()
@app.route('/dashboard')
def dashboard():

    if not admin_required():
        return "Access Denied"

    
    if 'user_id' not in session:
        return redirect('/')
    conn = sqlite3.connect('database/cinema_pr.db')
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM campaign")
    total_campaigns = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM event")
    total_events = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM influencer")
    total_influencers = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM media")
    total_media = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM invitation")
    total_invitations = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM invitation WHERE invitation_status='Accepted'")
    accepted = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM invitation WHERE invitation_status='Rejected'")
    rejected = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM report")
    total_reports = cursor.fetchone()[0]
    cursor.execute("""
SELECT event_name, event_date
FROM event
ORDER BY event_id DESC
LIMIT 5
""")

    recent_events = cursor.fetchall()

    conn.close()
    return render_template('dashboard.html',total_campaigns=total_campaigns,
        total_events=total_events,
        total_influencers=total_influencers,
        total_media=total_media,
        total_invitations=total_invitations,
        accepted=accepted,
        rejected=rejected,
        recent_events=recent_events,
        total_reports=total_reports
        )



@app.route('/campaign', methods=['GET', 'POST'])
def campaign():
    

    if not admin_required():
        return "Access Denied"

    if request.method == 'POST':

        movie_name = request.form['movie_name']
        production_house = request.form['production_house']
        genre = request.form['genre']
        release_date = request.form['release_date']
        budget = request.form['budget']

        conn = sqlite3.connect('database/cinema_pr.db')

        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO campaign
            (movie_name, production_house, genre, release_date, budget)

            VALUES (?, ?, ?, ?, ?)
        """,
        (
            movie_name,
            production_house,
            genre,
            release_date,
            budget
        ))

        conn.commit()
        conn.close()
        log_activity(f"Created Campaign: {movie_name}")
        return render_template(
            'campaign_success.html',
            movie_name=movie_name,
            production_house=production_house,
            genre=genre,
            release_date=release_date,
            budget=budget
        )

    return render_template('campaign.html')
    log_activity("Created a new campaign")
@app.route('/influencer_dashboard')
def influencer_dashboard():
    if not influencer_required():
        return "Access Denied"

    if 'user_id' not in session:
        return redirect('/')

    conn = sqlite3.connect('database/cinema_pr.db')
    cursor = conn.cursor()

    cursor.execute("""
    SELECT invitation_id,
       event_id,
       invitation_status
FROM invitation
WHERE recipient_name = ?
""",
(session['user_name'],))

    invitations = cursor.fetchall()

    conn.close()

    return render_template(
    'influencer_dashboard.html',
    invitations=invitations
    )  
@app.route('/accept_invitation/<int:invitation_id>')
def accept_invitation(invitation_id):
    if not influencer_required():
        return "Access Denied"
    conn = sqlite3.connect('database/cinema_pr.db')
    cursor = conn.cursor()

    cursor.execute("""
    UPDATE invitation
    SET invitation_status = 'Accepted'
    WHERE invitation_id = ?
    """, (invitation_id,))

    conn.commit()
    conn.close()

    return redirect('/influencer_dashboard')


@app.route('/reject_invitation/<int:invitation_id>')
def reject_invitation(invitation_id):
    if not influencer_required():
        return "Access Denied"
    conn = sqlite3.connect('database/cinema_pr.db')
    cursor = conn.cursor()
    cursor.execute("""
    UPDATE invitation
    SET invitation_status = 'Rejected'
    WHERE invitation_id = ?
    """, (invitation_id,))
    conn.commit()
    conn.close()
    return redirect('/influencer_dashboard')



@app.route('/media_dashboard')
def media_dashboard():
    if not media_required():
        return "Access Denied"

    if 'user_id' not in session:
        return redirect('/')
    conn = sqlite3.connect('database/cinema_pr.db')
    cursor = conn.cursor()

    cursor.execute("""
    SELECT
    invitation_id,
    event_id,
    invitation_status
    FROM invitation
    WHERE recipient_name = ?
    """,
    (session['user_name'],))

    invitations = cursor.fetchall()
    conn.close()

    return render_template(
    'media_dashboard.html',
    invitations=invitations
    )
@app.route('/accept_media_invitation/<int:invitation_id>')
def accept_media_invitation(invitation_id):
    if not media_required():
        return "Access Denied"

    conn = sqlite3.connect('database/cinema_pr.db')
    cursor = conn.cursor()

    cursor.execute("""
    UPDATE invitation
    SET invitation_status = 'Accepted'
    WHERE invitation_id = ?
    """, (invitation_id,))

    conn.commit()
    conn.close()

    return redirect('/media_dashboard')


@app.route('/reject_media_invitation/<int:invitation_id>')
def reject_media_invitation(invitation_id):

    if not media_required():
        return "Access Denied"

    conn = sqlite3.connect('database/cinema_pr.db')
    cursor = conn.cursor()

    cursor.execute("""
    UPDATE invitation
    SET invitation_status = 'Rejected'
    WHERE invitation_id = ?
    """, (invitation_id,))

    conn.commit()
    conn.close()

    return redirect('/media_dashboard')



@app.route('/event', methods=['GET', 'POST'])
def event():
    if not admin_required():
        return "Access Denied"

    conn = sqlite3.connect('database/cinema_pr.db')
    cursor = conn.cursor()

    cursor.execute(
        "SELECT campaign_id, movie_name FROM campaign"
    )

    campaigns = cursor.fetchall()

    if request.method == 'POST':

        campaign_id = request.form['campaign_id']
        event_name = request.form['event_name']
        event_type = request.form['event_type']
        venue = request.form['venue']
        event_date = request.form['event_date']
        status = request.form['status']

        cursor.execute("""
            INSERT INTO event
            (
                campaign_id,
                event_name,
                event_type,
                venue,
                event_date,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            campaign_id,
            event_name,
            event_type,
            venue,
            event_date,
            status
        ))

        conn.commit()
        conn.close()
        log_activity(f"Created Event: {event_name}")

        return render_template(
            'event_success.html',
            event_name=event_name,
            event_date=event_date
        )

    conn.close()

    return render_template(
        'event.html',
        campaigns=campaigns
    )
    log_activity("Created a new event")
@app.route('/influencer', methods=['GET', 'POST'])
def influencer():

    if not admin_required():
        return "Access Denied"

    if request.method == 'POST':

        influencer_name = request.form['influencer_name']
        platform = request.form['platform']
        followers = request.form['followers']
        category = request.form['category']
        email = request.form['email']
        status = request.form['status']
        conn = sqlite3.connect('database/cinema_pr.db')
        cursor = conn.cursor()
        cursor.execute("""
INSERT INTO influencer
(influencer_name, platform, followers, email, status)

VALUES (?, ?, ?, ?, ?)
""",
(
    influencer_name,
    platform,
    followers,
    email,
    status
))

        conn.commit()
        conn.close()
        log_activity(f"Added Influencer: {influencer_name}")

        return render_template(
            'influencer_success.html',
            influencer_name=influencer_name,
            platform=platform,
            followers=followers,
            category=category,
            email=email,
            status=status
        )

    return render_template('influencer.html')
    log_activity("Added a new influencer")
@app.route('/view_influencers')
def view_influencers():

    if not admin_required():
        return "Access Denied"

    


    search = request.args.get('search', '')

    conn = sqlite3.connect('database/cinema_pr.db')
    cursor = conn.cursor()

    if search:

        cursor.execute("""
        SELECT * FROM influencer
        WHERE
            influencer_name LIKE ?
            OR platform LIKE ?
            OR email LIKE ?
            OR status LIKE ?
        """,
        (
            '%' + search + '%',
            '%' + search + '%',
            '%' + search + '%',
            '%' + search + '%'
        ))

    else:

        cursor.execute("SELECT * FROM influencer")

    influencers = cursor.fetchall()

    conn.close()

    return render_template(
        'view_influencers.html',
        influencers=influencers,
        search=search
    )
@app.route('/media', methods=['GET', 'POST'])
def media():

    if not admin_required():
        return "Access Denied"

    if request.method == 'POST':

        media_name = request.form['media_name']
        media_type = request.form['media_type']
        contact_person = request.form['contact_person']
        email = request.form['email']
        status = request.form['status']

        conn = sqlite3.connect('database/cinema_pr.db')
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO media
        (media_name, channel_type, audience_reach, email, status)

        VALUES (?, ?, ?, ?, ?)
        """,
        (
            media_name,
            media_type,
            0,
            email,
            status
        ))

        conn.commit()
        conn.close()
        log_activity(f"Added Media Partner: {media_name}")

        return render_template(
            'media_success.html',
            media_name=media_name,
            media_type=media_type,
            contact_person=contact_person,
            email=email,
            status=status
        )

    return render_template('media.html')
    log_activity("Added a new media partner")
@app.route('/invitation', methods=['GET', 'POST'])
def invitation():

    if not admin_required():
        return "Access Denied"

    conn = sqlite3.connect('database/cinema_pr.db')
    cursor = conn.cursor()

    cursor.execute(
        "SELECT event_id, event_name FROM event"
    )

    events = cursor.fetchall()

    if request.method == 'POST':

        event_id = request.form['event_id']

        # Get Event Details

        cursor.execute("""
        SELECT
            event_name,
            venue,
            event_date
        FROM event
        WHERE event_id=?
        """, (event_id,))

        event = cursor.fetchone()

        event_name = event[0]
        venue = event[1]
        event_date = event[2]

        # -------------------------
        # Influencers
        # -------------------------

        cursor.execute("""
        SELECT
            i.influencer_name,
            i.email

        FROM event_influencer ei

        JOIN influencer i
        ON ei.influencer_id=i.influencer_id

        WHERE ei.event_id=?
        """, (event_id,))

        influencers = cursor.fetchall()

        for influencer in influencers:

            cursor.execute("""
            INSERT INTO invitation
            (
                event_id,
                recipient_name,
                recipient_type,
                invitation_status
            )

            VALUES (?, ?, ?, ?)
            """,
            (
                event_id,
                influencer[0],
                "Influencer",
                "Sent"
            ))

            # Send Email

            send_invitation_email(

                influencer[1],
                influencer[0],
                event_name,
                venue,
                event_date

            )

        # -------------------------
        # Media
        # -------------------------

        cursor.execute("""
        SELECT
            m.media_name,
            m.email

        FROM event_media em

        JOIN media m
        ON em.media_id=m.media_id

        WHERE em.event_id=?
        """, (event_id,))

        media_list = cursor.fetchall()

        for media in media_list:

            cursor.execute("""
            INSERT INTO invitation
            (
                event_id,
                recipient_name,
                recipient_type,
                invitation_status
            )

            VALUES (?, ?, ?, ?)
            """,
            (
                event_id,
                media[0],
                "Media",
                "Sent"
            ))

            # Send Email

            send_invitation_email(

                media[1],
                media[0],
                event_name,
                venue,
                event_date

            )

        conn.commit()

        conn.close()

        log_activity("Generated Invitations")

        return redirect('/view_invitations')

    conn.close()

    return render_template(
        'invitation.html',
        events=events
    )

   
@app.route('/analytics')
def analytics():

    if not admin_required():
        return "Access Denied"

    conn = sqlite3.connect('database/cinema_pr.db')
    cursor = conn.cursor()

    # Get total campaigns
    cursor.execute("SELECT COUNT(*) FROM campaign")
    total_campaigns = cursor.fetchone()[0]

    # Get total events
    cursor.execute("SELECT COUNT(*) FROM event")
    total_events = cursor.fetchone()[0]

    # Get total influencers
    cursor.execute("SELECT COUNT(*) FROM influencer")
    total_influencers = cursor.fetchone()[0]

    # Get total media partners
    cursor.execute("SELECT COUNT(*) FROM media")
    total_media = cursor.fetchone()[0]

    # Get total invitations
    cursor.execute("SELECT COUNT(*) FROM invitation")
    total_invitations = cursor.fetchone()[0]

    # Get total reports
    cursor.execute("SELECT COUNT(*) FROM report")
    total_reports = cursor.fetchone()[0]

    conn.close()

    return render_template(
        'analytics.html',
        total_campaigns=total_campaigns,
        total_events=total_events,
        total_influencers=total_influencers,
        total_media=total_media,
        total_invitations=total_invitations,
        total_reports=total_reports
    )
    
@app.route('/report', methods=['GET', 'POST'])
def report():

    conn = sqlite3.connect('database/cinema_pr.db')
    cursor = conn.cursor()

    cursor.execute(
        "SELECT event_id, event_name FROM event"
    )

    events = cursor.fetchall()

    if request.method == 'POST':

        event_id = request.form['event_id']
        contributor_name = session['user_name']
        contributor_type = session['role'].capitalize()
        report_text = request.form['report_text']
        coverage_link = request.form['coverage_link']

        cursor.execute("""
        INSERT INTO report
        (
            event_id,
            contributor_name,
            contributor_type,
            report_summary,
            report_link
        )

        VALUES (?, ?, ?, ?, ?)
        """,
        (
            event_id,
            contributor_name,
            contributor_type,
            report_text,
            coverage_link
        ))

        conn.commit()
        conn.close()
        log_activity("Submitted Coverage Report")

        return redirect('/view_reports')

    # For GET request
    conn.close()

    return render_template(
        'report.html',
        events=events
    )
    log_activity("Submitted a coverage report")

@app.route('/view_campaigns')
def view_campaigns():
    if not admin_required():
        return "Access Denied"


    search = request.args.get('search', '')

    conn = sqlite3.connect('database/cinema_pr.db')
    cursor = conn.cursor()

    if search:

        cursor.execute("""
        SELECT * FROM campaign
        WHERE movie_name LIKE ?
        OR production_house LIKE ?
        OR genre LIKE ?
        """,
        (
            '%' + search + '%',
            '%' + search + '%',
            '%' + search + '%'
        ))

    else:

        cursor.execute("SELECT * FROM campaign")

    campaigns = cursor.fetchall()

    conn.close()

    return render_template(
        'view_campaigns.html',
        campaigns=campaigns,
        search=search
    )
@app.route('/edit_campaign/<int:id>', methods=['GET', 'POST'])
def edit_campaign(id):
    if not admin_required():
        return "Access Denied"


    conn = sqlite3.connect('database/cinema_pr.db')
    cursor = conn.cursor()

    if request.method == 'POST':

        movie_name = request.form['movie_name']
        production_house = request.form['production_house']
        genre = request.form['genre']
        release_date = request.form['release_date']
        budget = request.form['budget']

        cursor.execute("""
            UPDATE campaign
            SET movie_name=?,
                production_house=?,
                genre=?,
                release_date=?,
                budget=?
            WHERE campaign_id=?
        """,
        (
            movie_name,
            production_house,
            genre,
            release_date,
            budget,
            id
        ))

        conn.commit()
        conn.close()

        return redirect('/view_campaigns')

    cursor.execute(
        "SELECT * FROM campaign WHERE campaign_id=?",
        (id,)
    )

    campaign = cursor.fetchone()

    conn.close()

    return render_template(
        'edit_campaign.html',
        campaign=campaign
    )
@app.route('/delete_campaign/<int:id>')
def delete_campaign(id):

    if not admin_required():
        return "Access Denied"

    conn = sqlite3.connect('database/cinema_pr.db')

    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM campaign WHERE campaign_id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/view_campaigns')
@app.route('/view_events')
def view_events():

    if not admin_required():
        return "Access Denied"

    search = request.args.get('search', '')

    conn = sqlite3.connect('database/cinema_pr.db')
    cursor = conn.cursor()

    if search:

        cursor.execute("""
        SELECT
            e.event_id,
            c.movie_name,
            e.event_name,
            e.event_type,
            e.venue,
            e.event_date,
            e.status
        FROM event e
        JOIN campaign c
        ON e.campaign_id = c.campaign_id

        WHERE
            e.event_name LIKE ?
            OR e.event_type LIKE ?
            OR e.venue LIKE ?
            OR c.movie_name LIKE ?
        """,
        (
            '%' + search + '%',
            '%' + search + '%',
            '%' + search + '%',
            '%' + search + '%'
        ))

    else:

        cursor.execute("""
        SELECT
            e.event_id,
            c.movie_name,
            e.event_name,
            e.event_type,
            e.venue,
            e.event_date,
            e.status
        FROM event e
        JOIN campaign c
        ON e.campaign_id = c.campaign_id
        """)

    events = cursor.fetchall()

    conn.close()

    return render_template(
        'view_events.html',
        events=events,
        search=search
    ) 
@app.route('/assign_influencer', methods=['GET', 'POST'])
def assign_influencer():

    if not admin_required():
        return "Access Denied"

    conn = sqlite3.connect('database/cinema_pr.db')
    cursor = conn.cursor()

    cursor.execute(
        "SELECT event_id, event_name FROM event"
    )
    events = cursor.fetchall()

    cursor.execute(
        "SELECT influencer_id, influencer_name FROM influencer"
    )
    influencers = cursor.fetchall()

    if request.method == 'POST':

        event_id = request.form['event_id']
        influencer_id = request.form['influencer_id']

        cursor.execute("""
            INSERT INTO event_influencer
            (event_id, influencer_id)

            VALUES (?, ?)
        """,
        (
            event_id,
            influencer_id
        ))

        conn.commit()
        conn.close()

        return "Influencer Assigned Successfully!"

    conn.close()

    return render_template(
        'assign_influencer.html',
        events=events,
        influencers=influencers
    )
@app.route('/edit_influencer/<int:id>', methods=['GET', 'POST'])
def edit_influencer(id):

    if not admin_required():
        return "Access Denied"

    conn = sqlite3.connect('database/cinema_pr.db')
    cursor = conn.cursor()

    if request.method == 'POST':

        influencer_name = request.form['influencer_name']
        platform = request.form['platform']
        followers = request.form['followers']
        email = request.form['email']
        status = request.form['status']

        cursor.execute("""
        UPDATE influencer
        SET influencer_name=?,
            platform=?,
            followers=?,
            email=?,
            status=?
        WHERE influencer_id=?
        """,
        (
            influencer_name,
            platform,
            followers,
            email,
            status,
            id
        ))

        conn.commit()
        conn.close()

        return redirect('/view_influencers')

    cursor.execute(
        "SELECT * FROM influencer WHERE influencer_id=?",
        (id,)
    )

    influencer = cursor.fetchone()

    conn.close()

    return render_template(
        'edit_influencer.html',
        influencer=influencer
    )
@app.route('/delete_influencer/<int:id>')
def delete_influencer(id):

    if not admin_required():
        return "Access Denied"

    conn = sqlite3.connect('database/cinema_pr.db')

    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM influencer WHERE influencer_id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/view_influencers')
@app.route('/view_assigned_influencers')
def view_assigned_influencers():
    if not admin_required():
        return "Access Denied"


    conn = sqlite3.connect('database/cinema_pr.db')
    cursor = conn.cursor()

    cursor.execute("""
    SELECT
        e.event_name,
        i.influencer_name

    FROM event_influencer ei

    JOIN event e
    ON ei.event_id = e.event_id

    JOIN influencer i
    ON ei.influencer_id = i.influencer_id
    """)

    assignments = cursor.fetchall()

    conn.close()

    return render_template(
        'view_assigned_influencers.html',
        assignments=assignments
    )
@app.route('/view_media')
def view_media():

    if not admin_required():
        return "Access Denied"

    search = request.args.get('search', '')

    conn = sqlite3.connect('database/cinema_pr.db')
    cursor = conn.cursor()

    if search:

        cursor.execute("""
        SELECT * FROM media
        WHERE
            media_name LIKE ?
            OR media_type LIKE ?
            OR email LIKE ?
            OR status LIKE ?
        """,
        (
            '%' + search + '%',
            '%' + search + '%',
            '%' + search + '%',
            '%' + search + '%'
        ))

    else:

        cursor.execute("SELECT * FROM media")

    media_list = cursor.fetchall()

    conn.close()

    return render_template(
        'view_media.html',
        media_list=media_list,
        search=search
    )
@app.route('/edit_media/<int:id>', methods=['GET', 'POST'])
def edit_media(id):
    if not admin_required():
        return "Access Denied"


    conn = sqlite3.connect('database/cinema_pr.db')
    cursor = conn.cursor()

    if request.method == 'POST':

        media_name = request.form['media_name']
        media_type = request.form['media_type']
        email = request.form['email']
        status = request.form['status']

        cursor.execute("""
        UPDATE media
        SET media_name=?,
            channel_type=?,
            email=?,
            status=?
        WHERE media_id=?
        """,
        (
            media_name,
            media_type,
            email,
            status,
            id
        ))

        conn.commit()
        conn.close()

        return redirect('/view_media')

    cursor.execute(
        "SELECT * FROM media WHERE media_id=?",
        (id,)
    )

    media = cursor.fetchone()

    conn.close()

    return render_template(
        'edit_media.html',
        media=media
    )
@app.route('/delete_media/<int:id>')
def delete_media(id):

    if not admin_required():
        return "Access Denied"

    conn = sqlite3.connect('database/cinema_pr.db')

    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM media WHERE media_id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/view_media')
@app.route('/assign_media', methods=['GET', 'POST'])
def assign_media():
    if not admin_required():
        return "Access Denied"

    conn = sqlite3.connect('database/cinema_pr.db')
    cursor = conn.cursor()

    cursor.execute(
        "SELECT event_id, event_name FROM event"
    )
    events = cursor.fetchall()

    cursor.execute(
        "SELECT media_id, media_name FROM media"
    )
    media_list = cursor.fetchall()

    if request.method == 'POST':

        event_id = request.form['event_id']
        media_id = request.form['media_id']

        cursor.execute("""
        INSERT INTO event_media
        (event_id, media_id)

        VALUES (?, ?)
        """,
        (
            event_id,
            media_id
        ))

        conn.commit()
        conn.close()

        return redirect('/assign_media')

    conn.close()

    return render_template(
        'assign_media.html',
        events=events,
        media_list=media_list
    )
@app.route('/view_assigned_media')
def view_assigned_media():

    if not admin_required():
        return "Access Denied"

    conn = sqlite3.connect('database/cinema_pr.db')
    cursor = conn.cursor()

    cursor.execute("""
    SELECT
        em.id,
        e.event_name,
        m.media_name

    FROM event_media em

    JOIN event e
    ON em.event_id = e.event_id

    JOIN media m
    ON em.media_id = m.media_id
    """)

    assignments = cursor.fetchall()

    conn.close()

    return render_template(
        'view_assigned_media.html',
        assignments=assignments
    )
@app.route('/view_invitations')
def view_invitations():
    if not admin_required():
        return "Access Denied"


    conn = sqlite3.connect('database/cinema_pr.db')

    cursor = conn.cursor()

    cursor.execute("""
    SELECT
        invitation_id,
        recipient_name,
        recipient_type,
        invitation_status

    FROM invitation
    """)

    invitations = cursor.fetchall()

    conn.close()

    return render_template(
        'view_invitations.html',
        invitations=invitations
    )
@app.route('/view_reports')
def view_reports():

    if not admin_required():
        return "Access Denied"

    search = request.args.get('search', '')

    conn = sqlite3.connect('database/cinema_pr.db')
    cursor = conn.cursor()

    if search:

        cursor.execute("""
        SELECT
            r.report_id,
            e.event_name,
            r.contributor_name,
            r.contributor_type,
            r.report_summary,
            r.report_link

        FROM report r

        JOIN event e
        ON r.event_id = e.event_id

        WHERE
            e.event_name LIKE ?
            OR r.contributor_name LIKE ?
            OR r.contributor_type LIKE ?
            OR r.report_summary LIKE ?
        """,
        (
            '%' + search + '%',
            '%' + search + '%',
            '%' + search + '%',
            '%' + search + '%'
        ))

    else:

        cursor.execute("""
        SELECT
            r.report_id,
            e.event_name,
            r.contributor_name,
            r.contributor_type,
            r.report_summary,
            r.report_link

        FROM report r

        JOIN event e
        ON r.event_id = e.event_id
        """)

    reports = cursor.fetchall()

    conn.close()

    return render_template(
        'view_reports.html',
        reports=reports,
        search=search
    )
@app.route('/ai_summary')
def ai_summary():

    if not admin_required():
        return "Access Denied"

    conn = sqlite3.connect('database/cinema_pr.db')
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM report")
    total_reports = cursor.fetchone()[0]

    cursor.execute("""
    SELECT COUNT(*)
    FROM report
    WHERE contributor_type='Influencer'
    """)
    influencer_reports = cursor.fetchone()[0]

    cursor.execute("""
    SELECT COUNT(*)
    FROM report
    WHERE contributor_type='Media'
       OR contributor_type='Media Partner'
    """)
    media_reports = cursor.fetchone()[0]

    conn.close()

    summary = f"""
AI Campaign Analysis

• Total coverage reports received: {total_reports}

• Influencer reports: {influencer_reports}

• Media reports: {media_reports}

Overall campaign publicity is progressing well.
Influencer engagement is strong and media participation has been successfully recorded.
Continue collecting reports to improve campaign reach.
"""

    return render_template(
        "ai_summary.html",
        summary=summary
    )
@app.route('/download_reports_pdf')
def download_reports_pdf():
    if not admin_required():
        return "Access Denied"


    conn = sqlite3.connect('database/cinema_pr.db')
    cursor = conn.cursor()

    cursor.execute("""
    SELECT
        r.report_id,
        e.event_name,
        r.contributor_name,
        r.contributor_type,
        r.report_summary

    FROM report r

    JOIN event e
    ON r.event_id = e.event_id
    """)

    reports = cursor.fetchall()
    conn.close()

    pdf_file = "Coverage_Reports.pdf"

    doc = SimpleDocTemplate(pdf_file)

    styles = getSampleStyleSheet()

    elements = []

    elements.append(
        Paragraph("<b>Cinema PR Management System</b>", styles['Title'])
    )

    elements.append(
        Paragraph("Coverage Reports", styles['Heading2'])
    )

    data = [
        ["ID", "Event", "Contributor", "Type", "Summary"]
    ]

    for report in reports:
        data.append([
            str(report[0]),
            report[1],
            report[2],
            report[3],
            report[4]
        ])

    table = Table(data)

    table.setStyle(TableStyle([

        ('BACKGROUND', (0,0), (-1,0), colors.darkblue),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),

        ('GRID', (0,0), (-1,-1), 1, colors.black),

        ('BACKGROUND', (0,1), (-1,-1), colors.beige),

        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),

        ('ALIGN', (0,0), (-1,-1), 'CENTER'),

        ('BOTTOMPADDING', (0,0), (-1,0), 10)

    ]))

    elements.append(table)

    doc.build(elements)

    return send_file(
        pdf_file,
        as_attachment=True
    )
@app.route('/logout')
def logout():


    session.clear()

    return redirect('/')
@app.route('/add_user', methods=['GET', 'POST'])
def add_user():
    if not admin_required():
        return "Access Denied"

    if 'user_id' not in session:
        return redirect('/')
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        role = request.form['role']
        conn = sqlite3.connect('database/cinema_pr.db')
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO users
        (
        name,
        email,
        password,
        role
        )
        VALUES (?, ?, ?, ?)
        """,
        (
        name,
        email,
        password,
        role
        ))

        conn.commit()
        conn.close()

        return "User Created Successfully!"
    return render_template('add_user.html')
@app.route('/view_users')
def view_users():

    if not admin_required():
        return "Access Denied"

    conn = sqlite3.connect('database/cinema_pr.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users")

    users = cursor.fetchall()

    conn.close()

    return str(users)
@app.route('/check_invitation')
def check_invitation():

    conn = sqlite3.connect('database/cinema_pr.db')
    cursor = conn.cursor()

    cursor.execute("PRAGMA table_info(invitation)")

    data = cursor.fetchall()

    conn.close()

    return str(data)
@app.route('/view_all_invitations')
def view_all_invitations():
    conn = sqlite3.connect('database/cinema_pr.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM invitation")

    data = cursor.fetchall()

    conn.close()

    return str(data)
@app.route('/submit_report/<int:event_id>', methods=['GET', 'POST'])
def submit_report(event_id):

    if request.method == "POST":

        report_text = request.form["report_text"]
        coverage_link = request.form["coverage_link"]

        contributor_name = session["user_name"]
        contributor_type = session["role"].capitalize()

        conn = sqlite3.connect("database/cinema_pr.db")
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO report
        (
            event_id,
            contributor_name,
            contributor_type,
            report_summary,
            report_link
        )

        VALUES (?, ?, ?, ?, ?)
        """,
        (
            event_id,
            contributor_name,
            contributor_type,
            report_text,
            coverage_link
        ))

        conn.commit()
        conn.close()

        if session["role"] == "influencer":
            return redirect("/influencer_dashboard")
        elif session["role"] == "media":
            return redirect("/media_dashboard")
        else:
            return redirect("/view_reports")

    return render_template(
        "submit_report.html",
        event_id=event_id,
        contributor_name=session["user_name"]
    )

@app.route('/routes')
def routes():
    output = []
    for rule in app.url_map.iter_rules():
        output.append(str(rule))
    return "<br>".join(sorted(output))
@app.route('/ai_assistant', methods=['GET', 'POST'])
def ai_assistant():

    answer = ""

    if request.method == "POST":

        question = request.form["question"].lower()

        conn = sqlite3.connect("database/cinema_pr.db")
        cursor = conn.cursor()

        if "campaign" in question:

            cursor.execute("SELECT COUNT(*) FROM campaign")
            total = cursor.fetchone()[0]

            answer = f"There are currently {total} campaigns."

        elif "event" in question:

            cursor.execute("SELECT COUNT(*) FROM event")
            total = cursor.fetchone()[0]

            answer = f"There are currently {total} events."

        elif "influencer" in question:

            cursor.execute("SELECT COUNT(*) FROM influencer")
            total = cursor.fetchone()[0]

            answer = f"There are currently {total} influencers."

        elif "media" in question:

            cursor.execute("SELECT COUNT(*) FROM media")
            total = cursor.fetchone()[0]

            answer = f"There are currently {total} media partners."

        elif "report" in question:

            cursor.execute("SELECT COUNT(*) FROM report")
            total = cursor.fetchone()[0]

            answer = f"There are currently {total} coverage reports."

        elif "accepted" in question:

            cursor.execute("""
                SELECT COUNT(*)
                FROM invitation
                WHERE invitation_status='Accepted'
            """)

            total = cursor.fetchone()[0]

            answer = f"{total} invitations have been accepted."

        elif "rejected" in question:

            cursor.execute("""
                SELECT COUNT(*)
                FROM invitation
                WHERE invitation_status='Rejected'
            """)

            total = cursor.fetchone()[0]

            answer = f"{total} invitations have been rejected."

        elif "latest campaign" in question:

            cursor.execute("""
                SELECT movie_name
                FROM campaign
                ORDER BY campaign_id DESC
                LIMIT 1
            """)

            row = cursor.fetchone()

            if row:
                answer = f"The latest campaign is '{row[0]}'."
            else:
                answer = "No campaigns found."

        elif "latest event" in question:

            cursor.execute("""
                SELECT event_name
                FROM event
                ORDER BY event_id DESC
                LIMIT 1
            """)

            row = cursor.fetchone()

            if row:
                answer = f"The latest event is '{row[0]}'."
            else:
                answer = "No events found."

        elif "summary" in question:

            cursor.execute("SELECT COUNT(*) FROM campaign")
            campaigns = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM event")
            events = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM report")
            reports = cursor.fetchone()[0]

            answer = f"""
System Summary

• Total Campaigns : {campaigns}
• Total Events : {events}
• Total Reports : {reports}

The Cinema PR Management System is running successfully.
"""     
        elif "recommend" in question or "suggestion" in question:
            cursor.execute("SELECT COUNT(*) FROM influencer")
            influencers = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM media")
            media = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM report")
            reports = cursor.fetchone()[0]
            answer = f"""
🤖 AI Recommendations

• Current Influencers : {influencers}

• Current Media Partners : {media}

• Coverage Reports : {reports}

Recommendations:

✅ Invite more influencers for wider audience reach.

✅ Increase media participation in future events.

✅ Encourage contributors to submit reports quickly.

✅ Monitor invitation acceptance regularly.

✅ Maintain consistent campaign promotion before release.
"""

        else:

            answer = """
Sorry, I don't understand that question.

Try asking:

• How many campaigns?
• How many events?
• How many influencers?
• How many media partners?
• How many reports?
• How many accepted invitations?
• How many rejected invitations?
• Latest campaign
• Latest event
• Summary
"""

        conn.close()
        log_activity("Used AI Assistant")

    return render_template(
        "ai_assistant.html",
        answer=answer
    )
    log_activity("Used AI Assistant")
@app.route('/marketing_strategy')
def marketing_strategy():

    conn = sqlite3.connect("database/cinema_pr.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT movie_name
        FROM campaign
        ORDER BY campaign_id DESC
        LIMIT 1
    """)

    movie = cursor.fetchone()

    conn.close()

    if movie:
        movie_name = movie[0]
    else:
        movie_name = "Your Movie"

    strategy = f"""
🎬 AI Marketing Strategy

Movie: {movie_name}

Recommended Actions

✅ Conduct an Audio Launch Event

✅ Invite Top Influencers

✅ Arrange TV Channel Interviews

✅ Publish News Articles

✅ Create Instagram Reels Campaign

✅ Upload Behind-the-scenes Videos

✅ Encourage YouTube Reviews

✅ Collect Coverage Reports after Events

Expected Result

• Higher Audience Reach
• Better Social Media Engagement
• Strong Movie Promotion
"""

    return render_template(
        "marketing_strategy.html",
        movie_name=movie_name,
        strategy=strategy
    )
@app.route("/activity_log")
def activity_log():

    if not admin_required():
        return "Access Denied"

    conn = sqlite3.connect("database/cinema_pr.db")

    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            username,
            role,
            activity,
            activity_time

        FROM activity_log

        ORDER BY log_id DESC
    """)

    logs = cursor.fetchall()

    conn.close()

    return render_template(
        "activity_log.html",
        logs=logs
    )




@app.route('/my_invitations')
def my_invitations():

    if not influencer_required() and not media_required():
        return "Access Denied"

    conn = sqlite3.connect("database/cinema_pr.db")
    cursor = conn.cursor()

    cursor.execute("""
    SELECT
        invitation_id,
        event.event_name,
        recipient_type,
        invitation_status

    FROM invitation

    JOIN event
    ON invitation.event_id = event.event_id

    WHERE recipient_name=?
    """,
    (session["user_name"],)
    )

    invitations = cursor.fetchall()

    conn.close()

    return render_template(
        "my_invitations.html",
        invitations=invitations
    )
import os

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(
        host="0.0.0.0",
        port=port,
        debug=False
    )