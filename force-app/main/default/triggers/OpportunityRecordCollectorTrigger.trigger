trigger OpportunityRecordCollectorTrigger on Opportunity (after insert, after update, after undelete) {
    BulkTriggerHandler.handleOpportunities(Trigger.new);
}
