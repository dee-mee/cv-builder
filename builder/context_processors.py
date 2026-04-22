STEPS = [(1,'Personal'),(2,'Skills'),(3,'Experience'),(4,'Projects'),(5,'Education')]

def steps_context(request):
    return {'steps': STEPS}
