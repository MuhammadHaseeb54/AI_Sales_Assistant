from database import SessionLocal, init_db
from models import BusinessKnowledge, Rule, Lead

def seed_truck_dispatch_data():
    db = SessionLocal()
    
    # 1. Initialize the database tables
    init_db()

    # 2. Add Truck Dispatching Business Knowledge [cite: 38, 74]
    # This represents the "World Model" for your assistant
    if not db.query(BusinessKnowledge).first():
        truck_dispatch_info = BusinessKnowledge(
            niche="Truck Dispatching & Logistics",
            services="Load finding, Rate negotiation, Document management (BOL/POD), and IFTA reporting.",
            pricing_plans="Tier 1: 5% per load, Tier 2: 8% per load (includes factoring support).",
            faqs="What is your dispatch fee? We charge 5-8%. Do you handle forced dispatch? No, you choose your loads.",
            objections="Your fee is too high: We negotiate 15% higher rates on average, covering our own cost."
        )
        db.add(truck_dispatch_info)
        print("✅ Truck Dispatching Knowledge Base added.")

    # 3. Add Logical Rules for Dispatching [cite: 83, 197]
    # These rules help the system "reason" about which leads are valuable
    if not db.query(Rule).first():
        rules = [
            Rule(condition_field="job_title", condition_value="Owner Operator", score_change=40, explanation="High intent: Individual truck owners need dispatchers immediately."),
            Rule(condition_field="job_title", condition_value="Fleet Manager", score_change=30, explanation="High value: Can bring multiple trucks to the service."),
            Rule(condition_field="company_size", condition_value="1", score_change=10, explanation="Small fleet: Easier to onboard.")
        ]
        db.add_all(rules)
        print("✅ Logistics Logic Rules added.")

    db.commit()
    db.close()
    print("\n🚀 Database Seeding Complete! You can now use the dashboard.")

if __name__ == "__main__":
    seed_truck_dispatch_data()