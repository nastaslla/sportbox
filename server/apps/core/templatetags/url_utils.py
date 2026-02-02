from django import template

register = template.Library()


@register.filter
def url_in_group(value, group_name):
    groups = {
        'user_related': {
            'user_list_moderator', 'user_profile_view', 'user_profile_detail_view',
            'user_achievement_list', 'user_achievement_edit', 'user_parent_list', 'user_payment_list'
        },
        'profile_related': {
            'profile_view', 'profile_detail_view', 'parent_list',
            'parent_create', 'parent_edit', 'achievement_list',
            'achievement_create', 'achievement_edit', 'achievement_delete',
            'achievement_moderate', 'payment_list', 'qr',
            'payment_event_list', 'account_change_password'
        },
        'payment_events_related': {
            'payment_event_list_moderator', 'payment_event_edit_moderator', 'payment_event_add_moderator',
        },
        'payments_related': {
            'payment_list_moderator', 'payment_upload_moderator'
        }
    }
    return value in groups.get(group_name, set())
