from django.shortcuts import get_object_or_404
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.views import generic
from django.db.models import F
from django.http import JsonResponse
from django.views.decorators.http import require_GET
# FLAW 5: Security Logging and Monitoring Failures - No explicit voting event log, fix
#import logging

#logger = logging.getLogger(__name__)

# Create your views here.

from .models import Question, Choice
from django.contrib.auth.decorators import login_required

class IndexView(generic.ListView):
    template_name = 'polls/index.html'
    context_object_name = 'latest_question_list'

    def get_queryset(self):
        return Question.objects.order_by('-pub_date')

class ResultsView(generic.DetailView):
    model = Question
    template_name = 'polls/results.html'

# FLAW 1: A01 Broken Access Control – Unrestricted Voting Access, fix
#@login_required
def vote(request, question_id):
    question = get_object_or_404(Question, pk=question_id)

    if request.method == 'POST':
        choice_id = request.POST.get('choice')

        selected_choice = get_object_or_404(
            Choice,
            pk=choice_id,
            question=question
        )

        selected_choice.votes = F('votes') + 1
        selected_choice.save()

# FLAW 5: Security Logging and Monitoring Failures - No explicit voting event log, fix
#        logger.info(
#            "Vote recorded: Question ID=%s, Choice ID=%s",
#            question.id,
#            selected_choice.id
#        )

        return HttpResponseRedirect(
            reverse('polls:results', args=(question.id,))
        )

    return HttpResponseRedirect(
        reverse('polls:detail', args=(question.id,))
    )

class DetailView(generic.DetailView):
    model = Question
    template_name = 'polls/detail.html'

@require_GET
def search_questions(request):

    lookup = request.GET.get('lookup')
    value = request.GET.get('q')

    questions = Question.objects.filter(
        **{lookup: value}
    )

# FLAW 3: A03 Injection - missing input validation, fix
#    search_term = request.GET.get('q', '')
#    questions = Question.objects.filter(
#        question_text__icontains=search_term
#    )

    results = [
        {
            'id': question.id,
            'question': question.question_text
        }
        for question in questions
    ]

    return JsonResponse(results, safe=False)