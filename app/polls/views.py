import logging
from django.shortcuts import get_object_or_404, render
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.utils import timezone
from django.views import generic
from opentelemetry import trace, metrics

from .models import Choice, Question

logger = logging.getLogger(__name__)
tracer = trace.get_tracer(__name__)
meter = metrics.get_meter(__name__)

# Define custom metrics
votes_counter = meter.create_counter(
    name="polls.votes",
    description="Number of votes cast",
    unit="{vote}",
)

vote_errors_counter = meter.create_counter(
    name="polls.vote.errors",
    description="Number of vote errors (no choice selected)",
    unit="{error}",
)


class IndexView(generic.ListView):
    template_name = 'polls/index.html'
    context_object_name = 'latest_question_list'

    def get_queryset(self):
        """
        Return the last five published questions (not including those set to be
        published in the future).
        """
        return Question.objects.filter(
            pub_date__lte=timezone.now()
        ).order_by('-pub_date')[:5]


class DetailView(generic.DetailView):
    model = Question
    template_name = 'polls/detail.html'

    def get_queryset(self):
        """
        Excludes any questions that aren't published yet.
        """
        return Question.objects.filter(pub_date__lte=timezone.now())


class ResultsView(generic.DetailView):
    model = Question
    template_name = 'polls/results.html'


def vote(request, question_id):
    question = get_object_or_404(Question, pk=question_id)
    try:
        selected_choice = question.choice_set.get(pk=request.POST['choice'])
    except (KeyError, Choice.DoesNotExist):
        # Record error metric and log
        vote_errors_counter.add(1)
        logger.warning(f"Vote error: no choice selected for question {question_id}")
        
        # Redisplay the question voting form.
        return render(request, 'polls/detail.html', {
            'question': question,
            'error_message': "You didn't select a choice.",
        })
    else:
        # Record successful vote with span
        with tracer.start_as_current_span("vote.save") as span:
            span.set_attribute("poll.question_id", question.id)
            span.set_attribute("poll.choice_id", selected_choice.id)
            
            selected_choice.votes += 1
            selected_choice.save()
            
            votes_counter.add(1, {"question_id": str(question.id)})
            logger.info(f"Vote recorded: question={question_id}, choice={selected_choice.id}")
        
        # Always return an HttpResponseRedirect after successfully dealing
        # with POST data. This prevents data from being posted twice if a
        # user hits the Back button.
        return HttpResponseRedirect(reverse('polls:results', args=(question.id,)))
