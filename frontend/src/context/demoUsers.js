// Pre-configured persona accounts for seamless demoing
export const DEMO_USERS = {
  citizen: {
    id: 2,
    email: 'citizen.alex@civicai.org',
    full_name: 'Alex Rivera',
    role: 'citizen',
    phone: '+1-555-0101',
    civic_credits: 240,
    token: 'demo-citizen-token'
  },
  officer: {
    id: 5,
    email: 'officer.roads@civicai.gov',
    full_name: 'Insp. David Chen',
    role: 'officer',
    phone: '+1-555-0200',
    badge: 'RD-4402',
    designation: 'Senior Pavement Engineer',
    performance_credits: 450,
    token: 'demo-officer-token'
  },
  admin: {
    id: 1,
    email: 'admin@civicai.gov',
    full_name: 'Chief Administrator Sarah Sterling',
    role: 'admin',
    phone: '+1-555-0100',
    token: 'demo-admin-token'
  }
};

