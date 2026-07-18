from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from app.schemas.contact import ContactCreate, ContactRersponse
from app.models.contact import ContactRequest as DBContactRequest
from app.core.database import get_db
from app.services.rate_limit import check_rate_limit
from app.services.ai import analyze_sentiment
from app.services.email import send_contact_emails
from app.core.logger import logger

router = APIRouter()

@router.post("/api/contact", response_model=ContactRersponse)
def submit_contact_form(request: Request, contact_data: ContactCreate, db: Session = Depends(get_db)):

    client_ip = request.client.host
    check_rate_limit(client_ip)

    sentiment = analyze_sentiment(contact_data.comment)

    db_contact = DBContactRequest(
        name=contact_data.name,
        phone=contact_data.phone,
        email=contact_data.email,
        comment=contact_data.comment,
        ai_sentiment=sentiment
    )
    db.add(db_contact)
    db.commit()
    db.refresh(db_contact)

    try:
        send_contact_emails(
            user_name=contact_data.name,
            user_email=contact_data.email,
            phone=contact_data.phone,
            comment=contact_data.comment
        )
    except Exception as e:
        logger.error(f"Failed while sending email for appeal {db_contact.id}: {str(e)}")

    logger.info(f"Success with appeal from {contact_data.email}")

    return db_contact