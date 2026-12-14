import {
  Users,
  Wallet,
  Heart,
  Footprints,
  Star,
  Ban,
  MessageCircle,
  CheckCircle2,
  Clock,
} from 'lucide-react'

const INTEREST_LABELS = {
  food: 'Food & cafés',
  shopping: 'Shopping',
  nature: 'Nature',
  culture: 'Culture & history',
  art: 'Art & museums',
  entertainment: 'Entertainment',
  photography: 'Photography',
  relaxation: 'Relaxation',
  local_experiences: 'Local experiences',
}

const PACE_LABELS = {
  relaxed: 'Relaxed',
  balanced: 'Balanced',
  packed: 'Packed',
}

function hasSubmitted(member) {
  return (
    member.budget !== null &&
    member.budget !== undefined &&
    Object.hasOwn(
      PACE_LABELS,
      member.preferences?.travel_pace
    )
  )
}

export default function GroupPreferences({
  members,
  currency,
  currentUserId,
}) {
  const submittedMembers = members.filter(hasSubmitted)

  const submittedCount = submittedMembers.length
  const totalMembers = members.length

  const progress = totalMembers > 0
    ? (submittedCount / totalMembers) * 100
    : 0

  const allSubmitted =
    totalMembers > 0 &&
    submittedCount === totalMembers

  const budgets = submittedMembers.map(
    (member) => Number(member.budget)
  )

  const totalBudget = budgets.reduce(
    (sum, budget) => sum + budget,
    0
  )

  const lowestBudget = budgets.length > 0
    ? Math.min(...budgets)
    : null

  function formatBudget(amount) {
    return Number(amount).toLocaleString('en-US', {
      maximumFractionDigits: 2,
    })
  }

  return (
    <section className="space-y-6 mt-12">

      {/* Section heading */}
      <div className="border-t border-cloud pt-8">
        <div className="flex items-center gap-2 mb-2">
          <Users size={25} className="text-primary-dark" />

          <h2 className="text-2xl font-extrabold">
            Your group's preferences
          </h2>
        </div>

        <p className="text-sm text-muted">
          Different dreams, one shared adventure.
        </p>
      </div>

      {/* Planning readiness */}
      <div className="bg-white border border-cloud
                      rounded-3xl p-6">

        <div className="flex justify-between
                        items-center gap-3 mb-3">

          <h3 className="font-extrabold">
            Planning readiness
          </h3>

          <span className="text-sm text-action font-bold">
            {submittedCount}/{totalMembers} members
          </span>

        </div>

        <div
          className="w-full h-3 bg-cloud
                     rounded-full overflow-hidden"
          role="progressbar"
          aria-label="Planning readiness"
          aria-valuenow={submittedCount}
          aria-valuemin={0}
          aria-valuemax={totalMembers || 1}
        >
          <div
            className="h-full bg-primary-dark
                       rounded-full transition-all"
            style={{ width: `${progress}%` }}
          />
        </div>

        <div className="flex items-center gap-2 mt-3">

          {allSubmitted ? (
            <>
              <CheckCircle2
                size={17}
                className="text-green-600"
              />
              <p className="text-sm text-green-600">
                Everyone has submitted their preferences!
              </p>
            </>
          ) : (
            <>
              <Clock size={17} className="text-muted" />
              <p className="text-sm text-muted">
                Waiting for {totalMembers - submittedCount}
                {' '}member(s) to submit preferences.
              </p>
            </>
          )}

        </div>
      </div>

      {/* Member cards */}
      <div className="grid md:grid-cols-2 gap-5">

        {members.map((member, index) => {
          const preferences = member.preferences || {}
          const submitted = hasSubmitted(member)

          const accent = index % 2 === 0
            ? 'bg-cloud'
            : 'bg-blush'

          return (
            <article
              key={member.user_id}
              className="bg-white border border-cloud
                         rounded-3xl overflow-hidden"
            >

              {/* Member header */}
              <div className={`${accent} p-5
                               flex items-center gap-3`}>

                <div className="w-12 h-12 rounded-full
                                bg-white flex items-center
                                justify-center text-action
                                font-extrabold text-xl">

                  {member.name.charAt(0).toUpperCase()}

                </div>

                <div className="flex-1 min-w-0">

                  <h3 className="font-extrabold truncate">
                    {member.name}

                    {member.user_id === currentUserId && (
                      <span className="text-xs text-action ml-2">
                        (You)
                      </span>
                    )}
                  </h3>

                  <p className="text-xs text-muted">
                    {member.is_owner ? 'Organizer' : 'Member'}
                  </p>

                </div>

                {submitted ? (
                  <CheckCircle2
                    size={20}
                    className="text-green-600"
                    aria-label="Preferences submitted"
                  />
                ) : (
                  <Clock
                    size={20}
                    className="text-muted"
                    aria-label="Preferences pending"
                  />
                )}

              </div>

              {/* Member preferences */}
              {submitted ? (
                <div className="p-5 space-y-5">

                  {/* Budget */}
                  <div>
                    <div className="flex items-center
                                    gap-2 text-muted text-xs mb-1">
                      <Wallet size={15} />
                      Personal budget
                    </div>

                    <p className="text-2xl font-extrabold">
                      {formatBudget(member.budget)}

                      <span className="text-sm text-action ml-2">
                        {currency}
                      </span>
                    </p>
                  </div>

                  <hr className="border-cloud" />

                  {/* Pace */}
                  <div>
                    <div className="flex items-center
                                    gap-2 mb-2 text-sm font-bold">
                      <Footprints
                        size={17}
                        className="text-primary-dark"
                      />
                      Travel pace
                    </div>

                    <span className={`${accent} rounded-full
                                      px-3 py-1 text-sm`}>
                      {PACE_LABELS[preferences.travel_pace]}
                    </span>
                  </div>

                  {/* Interests */}
                  <div>
                    <div className="flex items-center
                                    gap-2 mb-2 text-sm font-bold">
                      <Heart
                        size={17}
                        className="text-primary-dark"
                      />
                      Interests
                    </div>

                    <div className="flex flex-wrap gap-2">

                      {(preferences.interests || []).map(
                        (interest) => (
                          <span
                            key={interest}
                            className={`${accent} rounded-full
                                        px-3 py-1 text-xs`}
                          >
                            {INTEREST_LABELS[interest] || interest}
                          </span>
                        )
                      )}

                      {!preferences.interests?.length && (
                        <p className="text-xs text-muted">
                          No specific interests selected.
                        </p>
                      )}

                    </div>
                  </div>

                  {/* Must-have */}
                  <div>
                    <div className="flex items-center
                                    gap-2 mb-2 text-sm font-bold">
                      <Star
                        size={17}
                        className="text-primary-dark"
                      />
                      Must-have experiences
                    </div>

                    <p className="text-sm text-muted
                                  whitespace-pre-wrap wrap-break-word">
                      {preferences.must_have || 'None specified'}
                    </p>
                  </div>

                  {/* Avoid */}
                  <div>
                    <div className="flex items-center
                                    gap-2 mb-2 text-sm font-bold">
                      <Ban
                        size={17}
                        className="text-primary-dark"
                      />
                      Things to avoid
                    </div>

                    <p className="text-sm text-muted
                                  whitespace-pre-wrap wrap-break-word">
                      {preferences.avoid || 'None specified'}
                    </p>
                  </div>

                  {/* Additional notes */}
                  {preferences.additional_notes && (
                    <div>
                      <div className="flex items-center
                                      gap-2 mb-2 text-sm font-bold">
                        <MessageCircle
                          size={17}
                          className="text-primary-dark"
                        />
                        Additional notes
                      </div>

                      <p className="text-sm text-muted
                                    whitespace-pre-wrap wrap-break-word">
                        {preferences.additional_notes}
                      </p>
                    </div>
                  )}

                </div>
              ) : (
                <div className="p-8 text-center">

                  <Clock
                    size={30}
                    className="text-primary mx-auto mb-3"
                  />

                  <p className="font-bold text-sm">
                    Preferences pending
                  </p>

                  <p className="text-xs text-muted mt-2">
                    This member hasn't submitted
                    their preferences yet.
                  </p>

                </div>
              )}

            </article>
          )
        })}

      </div>

      {/* Budget summary */}
      {submittedCount > 0 && (
        <div className="bg-cloud rounded-3xl p-6">

          <div className="flex items-center gap-2 mb-5">
            <Wallet size={22} className="text-action" />

            <h3 className="text-lg font-extrabold">
              Group budget summary
            </h3>
          </div>

          <div className="grid sm:grid-cols-2 gap-5">

            <div>
              <p className="text-sm text-muted mb-1">
                Total submitted budget
              </p>

              <p className="text-2xl font-extrabold">
                {formatBudget(totalBudget)}
                <span className="text-sm ml-2">{currency}</span>
              </p>
            </div>

            <div>
              <p className="text-sm text-muted mb-1">
                Lowest submitted personal budget
              </p>

              <p className="text-2xl font-extrabold">
                {formatBudget(lowestBudget)}
                <span className="text-sm ml-2">{currency}</span>
              </p>
            </div>

          </div>

          {!allSubmitted && (
            <p className="text-xs text-action mt-4">
              This summary only includes members who have
              submitted their preferences.
            </p>
          )}

          <p className="text-xs text-muted mt-4">
            Our AI will consider each member's individual
            budget when planning your shared adventure.
          </p>

        </div>
      )}

    </section>
  )
}